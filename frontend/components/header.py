import html

import streamlit as st


PAGE_DESCRIPTIONS = {
    "Dashboard": "A live overview of sentiment and review activity.",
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
}


def render_header(page, title, icon="", active_batch_name=None):
    description = PAGE_DESCRIPTIONS.get(page, "")
    safe_title = html.escape(title)
    safe_icon = html.escape(icon)
    batch = ""
    if active_batch_name and active_batch_name != "All Data":
        batch = (
            '<div class="rs-page-batch">Active batch: '
            f"{html.escape(active_batch_name)}</div>"
        )
    st.markdown(
        f"""
        <div class="page-header">
          <div class="page-header-icon" aria-hidden="true">{safe_icon}</div>
          <div>
            <div class="rs-page-title">{safe_title}</div>
            <div class="rs-page-subtitle">{html.escape(description)}</div>
          </div>
          {batch}
        </div>
        """,
        unsafe_allow_html=True,
    )
