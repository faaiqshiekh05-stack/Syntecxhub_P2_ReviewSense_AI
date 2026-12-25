import html

import streamlit as st

from components.theme import THEME_MODES, write_theme_cookie


PAGE_DESCRIPTIONS = {
    "Gallery": "Explore the review-analysis capabilities already in the app.",
    "Dashboard": "An overview of sentiment and review activity.",
    "Single Analysis": "Analyze one review and inspect its sentiment result.",
    "Batch Processing": "Upload a review file and analyze its contents.",
    "Web Scraper": "Collect and analyze reviews from supported sources.",
    "Aspect Analysis": "Compare what customers say about product aspects.",
    "Product Intelligence": "Explore product sentiment and review-based signals.",
    "Voice of Customer": "Find recurring themes in customers' own words.",
    "Product Quality Inspector": "Review product-quality issues with source evidence.",
    "Customer Journey": "Organize customer feedback by journey stage.",
    "Innovation Suggestions": "Turn negative feedback into grounded product ideas.",
    "Batch History": "Browse and manage previously analyzed batches.",
    "History": "Review your individual analysis history.",
    "BI Reports": "Explore aggregate business intelligence from reviews.",
    "Model Performance": "Inspect stored labels and measured evaluation metrics.",
    "Ban Products": "Review products flagged by the configured risk threshold.",
    "Dataset Intelligence": "Understand dataset coverage and data quality.",
    "Settings": "Configure preferences for this ReviewSense workspace.",
    "AI Chatbot": "Ask questions grounded in your review data.",
    "Review Detective": "Review evidence and AI-suggested causes tied to cited reviews.",
}


def render_header(page, title, icon="", active_batch_name=None):
    description = PAGE_DESCRIPTIONS.get(page, "")
    safe_title = html.escape(title)
    safe_icon = html.escape(icon)
    mode = st.session_state["theme_mode"]
    if st.session_state.get("theme_switcher_mode") != mode:
        st.session_state["theme_switcher"] = mode
        st.session_state["theme_switcher_mode"] = mode

    with st.container(key="rs_page_header"):
        title_column, batch_column, theme_column = st.columns(
            [6, 2.2, 3.8],
            vertical_alignment="center",
            gap="small",
        )
        with title_column:
            st.markdown(
                f"""
                <div class="page-header">
                  <div class="page-header-icon" aria-hidden="true">{safe_icon}</div>
                  <div>
                    <div class="rs-page-title">{safe_title}</div>
                    <div class="rs-page-subtitle">{html.escape(description)}</div>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        if active_batch_name and active_batch_name != "All Data":
            with batch_column:
                st.markdown(
                    '<div class="rs-page-batch">Active batch: '
                    f"{html.escape(active_batch_name)}</div>",
                    unsafe_allow_html=True,
                )
        with theme_column:
            mode_labels = {
                "light": "☀ Light",
                "dark": "☾ Dark",
                "system": "▣ System",
            }
            selected_mode = st.segmented_control(
                "Theme",
                options=THEME_MODES,
                default=mode,
                format_func=lambda value: mode_labels[value],
                key="theme_switcher",
                help="Choose the workspace appearance.",
                label_visibility="collapsed",
                width="stretch",
                required=True,
            )
            if selected_mode != mode:
                st.session_state["theme_mode"] = selected_mode
                st.session_state["theme_switcher_mode"] = selected_mode
                write_theme_cookie(selected_mode)
                st.rerun()
            write_theme_cookie(mode)
