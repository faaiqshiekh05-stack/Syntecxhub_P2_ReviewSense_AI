import html

import requests
import streamlit as st


SUGGESTED_QUESTIONS = (
    "Explain sentiment analysis.",
    "What is aspect-based sentiment analysis?",
    "How does ReviewSense AI work?",
    "Explain product review insights.",
    "What does BERT contribute?",
)

WELCOME_MESSAGE = (
    "Hello! I'm your ReviewSense AI assistant. I can help you analyze reviews, "
    "discover product insights, identify customer complaints, and understand "
    "your data."
)

_VOICE_COMPONENT_HTML = """
<div class="rs-asst-voice-controls">
  <button class="rs-asst-voice-button rs-asst-speak" type="button" hidden>Speak</button>
  <button class="rs-asst-voice-button rs-asst-listen" type="button" hidden>Listen</button>
  <span class="rs-asst-voice-status" role="status" aria-live="polite"></span>
</div>
"""

_VOICE_COMPONENT_JS = """
export default function(component) {
  const { data, parentElement, setStateValue } = component;
  const root = parentElement.querySelector(".rs-asst-voice-controls");
  if (!root) return;

  const speakButton = root.querySelector(".rs-asst-speak");
  const listenButton = root.querySelector(".rs-asst-listen");
  const status = root.querySelector(".rs-asst-voice-status");
  const recognitionType = window.SpeechRecognition || window.webkitSpeechRecognition;
  const speechSupported =
    typeof window.speechSynthesis !== "undefined" &&
    typeof window.SpeechSynthesisUtterance === "function";
  const speechText = typeof data?.speech_text === "string" ? data.speech_text : "";

  setStateValue("supports_recognition", Boolean(recognitionType));
  setStateValue("supports_speech", speechSupported);
  speakButton.hidden = !recognitionType || root.dataset.recognitionBlocked === "true";
  listenButton.hidden = !speechSupported || !speechText.trim();

  if (!recognitionType) {
    status.textContent = "Voice input is not supported in this browser. You can still type.";
  } else {
    if (!root._rsAsstRecognition) {
      const recognition = new recognitionType();
      recognition.continuous = false;
      recognition.interimResults = false;
      recognition.lang = navigator.language || "en-US";
      recognition.onstart = () => {
        root.dataset.listening = "true";
        root.dataset.recognitionBlocked = "false";
        root.dataset.voiceError = "";
        status.textContent = "Listening…";
        setStateValue("is_listening", true);
      };
      recognition.onresult = (event) => {
        let transcript = "";
        for (let index = event.resultIndex; index < event.results.length; index += 1) {
          if (event.results[index].isFinal) {
            transcript += event.results[index][0].transcript;
          }
        }
        transcript = transcript.trim();
        if (transcript) {
          const nextId = `${Date.now()}-${Number(root.dataset.recognitionSequence || "0") + 1}`;
          root.dataset.recognitionSequence = String(Number(root.dataset.recognitionSequence || "0") + 1);
          setStateValue("recognized_text", transcript);
          setStateValue("recognized_id", nextId);
        }
      };
      recognition.onerror = (event) => {
        const blocked = ["not-allowed", "service-not-allowed", "audio-capture"].includes(event.error);
        if (blocked) {
          root.dataset.recognitionBlocked = "true";
          status.textContent = "Voice input is not supported in this browser. You can still type.";
          speakButton.hidden = true;
        } else if (event.error === "no-speech") {
          root.dataset.voiceError = "No speech detected. You can still type.";
          status.textContent = root.dataset.voiceError;
        } else {
          root.dataset.voiceError = "Voice input could not be completed. You can still type.";
          status.textContent = root.dataset.voiceError;
        }
        setStateValue("is_listening", false);
        setStateValue("supports_recognition", !blocked);
      };
      recognition.onend = () => {
        root.dataset.listening = "false";
        setStateValue("is_listening", false);
        if (root.dataset.recognitionBlocked !== "true") {
          status.textContent = root.dataset.voiceError || "";
        }
      };
      root._rsAsstRecognition = recognition;
    }

    if (root.dataset.listening !== "true" && root.dataset.recognitionBlocked !== "true") {
      status.textContent = root.dataset.voiceError || "";
    }

    speakButton.onclick = () => {
      root.dataset.voiceError = "";
      status.textContent = "";
      try {
        root._rsAsstRecognition.start();
      } catch (error) {
        root.dataset.voiceError = "Voice input could not start. You can still type.";
        status.textContent = root.dataset.voiceError;
      }
    };
  }

  listenButton.textContent = root.dataset.speaking === "true" ? "Stop" : "Listen";
  listenButton.onclick = () => {
    if (root.dataset.speaking === "true") {
      root.dataset.speaking = "false";
      listenButton.textContent = "Listen";
      window.speechSynthesis.cancel();
      setStateValue("is_speaking", false);
      return;
    }

    window.speechSynthesis.cancel();
    const utterance = new window.SpeechSynthesisUtterance(speechText);
    root.dataset.speaking = "true";
    listenButton.textContent = "Stop";
    const finishSpeech = () => {
      root.dataset.speaking = "false";
      listenButton.textContent = "Listen";
      setStateValue("is_speaking", false);
    };
    utterance.onend = finishSpeech;
    utterance.onerror = finishSpeech;
    setStateValue("is_speaking", true);
    window.speechSynthesis.speak(utterance);
  };
}
"""

def _used_reviews_count(used_reviews):
    if isinstance(used_reviews, int) and not isinstance(used_reviews, bool):
        return max(used_reviews, 0)
    if isinstance(used_reviews, (list, tuple)):
        return len(used_reviews)
    return 0


def render_chat_message(item):
    role = item.get("role", "assistant")
    content = html.escape(str(item.get("content", "")))
    if role == "user":
        row_class = "rs-chat-row rs-chat-user"
        bubble_class = "rs-chat-bubble rs-chat-user-bubble"
    else:
        row_class = "rs-chat-row rs-chat-assistant"
        bubble_class = "rs-chat-bubble rs-chat-assistant-bubble"
        if item.get("is_error"):
            bubble_class += " rs-chat-error"

    st.markdown(
        f'<div class="{row_class}"><div class="{bubble_class}">{content}</div></div>',
        unsafe_allow_html=True,
    )
    used_reviews_count = _used_reviews_count(item.get("used_reviews", 0))
    if role == "assistant" and used_reviews_count > 0:
        st.caption(f"Based on {used_reviews_count} reviews")


def _append_error(chat_messages, error):
    chat_messages.append(
        {
            "role": "assistant",
            "content": error,
            "is_error": True,
        }
    )


def submit_chat_message(message, api_url, headers, on_unauthorized):
    chat_messages = st.session_state["chat_messages"]
    history = [
        {"role": item["role"], "content": item["content"]}
        for item in chat_messages[-10:]
        if "role" in item and "content" in item and not item.get("is_error")
    ]
    chat_messages.append({"role": "user", "content": message})

    try:
        with st.spinner("Thinking..."):
            response = requests.post(
                f"{api_url}/chat",
                json={
                    "message": message,
                    "history": history,
                    "batch_id": st.session_state["selected_batch_id"],
                },
                headers=headers,
                timeout=35,
            )
    except requests.RequestException as exc:
        error = str(exc) or "The chatbot request could not be completed."
        _append_error(chat_messages, error)
        return {"error": error}

    if response.status_code == 401:
        on_unauthorized()
        return None

    try:
        payload = response.json()
    except ValueError:
        error = response.text.strip() or f"The chatbot returned HTTP {response.status_code}."
        _append_error(chat_messages, error)
        return {"error": error}

    if response.status_code == 200:
        if not isinstance(payload, dict) or not isinstance(payload.get("answer"), str):
            error = "The chatbot response did not contain answer text."
            _append_error(chat_messages, error)
            return {"error": error}
        used_reviews_count = _used_reviews_count(payload.get("used_reviews", 0))
        answer = payload["answer"]
        chat_messages.append(
            {
                "role": "assistant",
                "content": answer,
                "used_reviews": used_reviews_count,
            }
        )
        return {"answer": answer, "used_reviews": used_reviews_count}

    detail = payload.get("detail") if isinstance(payload, dict) else None
    error = str(detail) if detail is not None else response.text.strip()
    if not error:
        error = f"The chatbot returned HTTP {response.status_code}."
    _append_error(chat_messages, error)
    return {"error": error}


def _clear_chat():
    st.session_state["chat_messages"] = []
    st.session_state["assistant_pending_message"] = None
    st.session_state["rs_assistant_draft"] = ""
    st.rerun()


def _queue_message(message):
    st.session_state["assistant_pending_message"] = message
    st.rerun()


def _close_assistant():
    st.session_state["assistant_open"] = False
    st.rerun()


def _on_voice_component_state_change():
    return None


def _render_voice_component(speech_text):
    voice_component = st.components.v2.component(
        "reviewsense_assistant_voice",
        html=_VOICE_COMPONENT_HTML,
        js=_VOICE_COMPONENT_JS,
        isolate_styles=False,
    )
    return voice_component(
        key="rs_asst_voice_component",
        data={"speech_text": speech_text},
        height=42,
        on_recognized_text_change=_on_voice_component_state_change,
        on_recognized_id_change=_on_voice_component_state_change,
        on_supports_recognition_change=_on_voice_component_state_change,
        on_supports_speech_change=_on_voice_component_state_change,
        on_is_listening_change=_on_voice_component_state_change,
        on_is_speaking_change=_on_voice_component_state_change,
    )


def render_assistant(api_url, auth_headers, handle_unauthorized):
    if not st.session_state.get("assistant_open", False):
        if st.button(
            "✦",
            key="rs_assistant_launcher",
            type="primary",
            help="Ask ReviewSense AI",
        ):
            st.session_state["assistant_open"] = not st.session_state.get("assistant_open", False)
            st.rerun()
        return

    if st.button(
        "Close assistant",
        key="rs_assistant_backdrop",
        help="Close assistant",
    ):
        _close_assistant()

    with st.container(key="rs_drawer"):
        with st.container(key="rs_drawer_header"):
            title, controls = st.columns([1, 1], gap="small")
            with title:
                st.markdown(
                    """
                    <div class="rs-assistant-heading">
                      <span class="rs-assistant-avatar">✦</span>
                      <span class="rs-assistant-title">
                        <strong>AI Assistant</strong>
                        <small class="rs-assistant-status">Ready</small>
                        <small class="rs-assistant-note">Answers come from the configured LLM and your stored data.</small>
                      </span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with controls:
                expand, close, close_text = st.columns([1, 1, 1.4], gap="small")
                with expand:
                    if st.button("↗", key="rs_assistant_expand", help="Open full page"):
                        st.session_state["assistant_open"] = False
                        st.session_state["active_menu"] = "AI Chatbot"
                        st.rerun()
                with close:
                    if st.button("×", key="rs_assistant_close", help="Close assistant"):
                        _close_assistant()
                with close_text:
                    if st.button("Close", key="rs_assistant_close_text", help="Close assistant"):
                        _close_assistant()
            st.markdown('<div class="rs-assistant-divider"></div>', unsafe_allow_html=True)

        pending_message = st.session_state.get("assistant_pending_message")
        chat_messages = st.session_state["chat_messages"]
        selected_question = None
        with st.container(key="rs_drawer_messages"):
            if st.button(
                "New chat",
                key="rs_assistant_new_chat",
                type="secondary",
                disabled=pending_message is not None,
            ):
                _clear_chat()

            chat_messages = st.session_state["chat_messages"]
            if not chat_messages:
                render_chat_message(
                    {"role": "assistant", "content": WELCOME_MESSAGE}
                )
                st.markdown("**Suggested questions**")
                with st.container(key="rs_assistant_suggestions"):
                    for index, question in enumerate(SUGGESTED_QUESTIONS):
                        if st.button(
                            question,
                            key=f"rs_assistant_suggestion_{index}",
                            type="secondary",
                            width="content",
                            disabled=pending_message is not None,
                        ):
                            selected_question = question
            else:
                for item in chat_messages:
                    render_chat_message(item)

        last_answer = next(
            (
                item
                for item in reversed(chat_messages)
                if item.get("role") == "assistant" and not item.get("is_error")
            ),
            None,
        )
        voice_state = _render_voice_component(
            str(last_answer.get("content", "")) if last_answer else ""
        )
        recognized_text = voice_state.get("recognized_text")
        recognized_id = voice_state.get("recognized_id")
        if recognized_text and recognized_id != st.session_state.get(
            "rs_asst_last_recognized_id"
        ):
            st.session_state["rs_asst_last_recognized_id"] = recognized_id
            st.session_state["rs_assistant_draft"] = recognized_text
        st.caption("Uses your browser's speech features.")

        with st.form("rs_assistant_form", clear_on_submit=True):
            input_column, send_column = st.columns([5, 1], gap="small")
            with input_column:
                prompt = st.text_input(
                    "Message",
                    key="rs_assistant_draft",
                    placeholder="Ask about your reviews...",
                    label_visibility="collapsed",
                    disabled=pending_message is not None,
                )
            with send_column:
                send = st.form_submit_button(
                    "Send",
                    key="rs_assistant_send",
                    type="primary",
                    use_container_width=True,
                    disabled=pending_message is not None,
                )

        if pending_message is not None:
            try:
                submit_chat_message(
                    pending_message,
                    api_url,
                    auth_headers(),
                    handle_unauthorized,
                )
            finally:
                st.session_state["assistant_pending_message"] = None
            st.rerun()
        elif selected_question:
            _queue_message(selected_question)
        elif send and prompt.strip():
            _queue_message(prompt.strip())
