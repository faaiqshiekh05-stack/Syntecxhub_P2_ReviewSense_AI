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

    st.markdown('<div class="rs-drawer-backdrop"></div>', unsafe_allow_html=True)
    with st.container(key="rs_drawer"):
        with st.container(key="rs_drawer_header"):
            title, expand, close = st.columns([7, 1, 1])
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
            with expand:
                if st.button("↗", key="rs_assistant_expand", help="Open the AI Chatbot page"):
                    st.session_state["assistant_open"] = False
                    st.session_state["active_menu"] = "AI Chatbot"
                    st.rerun()
            with close:
                if st.button("×", key="rs_assistant_close", help="Close assistant"):
                    st.session_state["assistant_open"] = False
                    st.rerun()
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
