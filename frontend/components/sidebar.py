import html

import streamlit as st


NAV_GROUPS = (
    ("OVERVIEW", ("Gallery", "Dashboard")),
    ("ANALYSIS", ("Single Analysis", "Batch Processing", "Web Scraper")),
    (
        "INTELLIGENCE",
        (
            "Aspect Analysis",
            "Product Intelligence",
            "Voice of Customer",
            "Product Quality Inspector",
            "Customer Journey",
            "Innovation Suggestions",
            "Review Detective",
        ),
    ),
    (
        "REPORTING",
        ("Batch History", "History", "BI Reports", "Model Performance"),
    ),
    ("MANAGEMENT", ("Ban Products", "Dataset Intelligence", "Settings")),
    ("AI ASSISTANT", ("AI Chatbot",)),
)


def _sign_out():
    st.session_state["logged_in"] = False
    st.session_state["user_name"] = ""
    st.session_state["user_id"] = None
    st.session_state["access_token"] = None
    st.session_state["selected_batch_id"] = None
    st.session_state["selected_batch_name"] = "All Data"
    st.session_state["chat_messages"] = []
    st.session_state["assistant_open"] = False
    st.session_state["assistant_pending_message"] = None
    st.session_state["active_menu"] = "Gallery"
    st.rerun()


def render_sidebar():
    with st.sidebar:
        st.markdown(
            """
            <div class="rs-sidebar-brand">
              <strong>ReviewSense AI</strong>
              <span>Clear signals from customer feedback</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        for heading, pages in NAV_GROUPS:
            st.markdown(
                f'<div class="rs-nav-heading">{html.escape(heading)}</div>',
                unsafe_allow_html=True,
            )
            for page in pages:
                active = st.session_state.get("active_menu", "Gallery") == page
                if st.button(
                    page,
                    key=f"nav_{page.lower().replace(' ', '_')}",
                    type="primary" if active else "secondary",
                    use_container_width=True,
                ):
                    st.session_state["active_menu"] = page
                    st.rerun()

        st.markdown(
            '<div class="rs-nav-heading">SENTIMENT ENGINE</div>',
            unsafe_allow_html=True,
        )
        st.selectbox(
            "",
            ["TextBlob (Fast)", "BERT (Deep Learning)", "GPT-4 (LLM)"],
            key="sentiment_model",
            label_visibility="collapsed",
        )
        st.caption(
            "TextBlob is the active sentiment engine. Other labels are stored for comparison only."
        )

        if st.session_state.get("selected_batch_id"):
            batch_name = html.escape(
                str(st.session_state.get("selected_batch_name", "Active batch"))
            )
            st.markdown(
                f"""
                <div class="rs-user-block">
                  <small>ACTIVE BATCH</small><br>
                  <strong>{batch_name}</strong>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button("Clear active batch", key="clear_active_batch", use_container_width=True):
                st.session_state["selected_batch_id"] = None
                st.session_state["selected_batch_name"] = "All Data"
                st.rerun()

        st.markdown(
            f"""
            <div class="rs-user-block">
              <small>SIGNED IN AS</small><br>
              <strong>{html.escape(str(st.session_state.get("user_name") or "User"))}</strong>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button(
            "Sign out",
            key="rs_sign_out",
            type="secondary",
            use_container_width=True,
        ):
            _sign_out()
