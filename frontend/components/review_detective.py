import html

import requests
import streamlit as st

from components.header import render_header


_CARD_STYLES = """
<style>
.rs-det-card {
  background: var(--rs-card);
  border: 1px solid var(--rs-border);
  border-radius: 14px;
  padding: 14px 16px;
  margin: 0 0 10px;
  color: var(--rs-text);
  overflow-wrap: anywhere;
}
.rs-det-meta {
  color: var(--rs-muted);
  font-size: 0.82rem;
  margin-bottom: 8px;
}
.rs-det-sentiment {
  display: inline-block;
  border-radius: 999px;
  padding: 2px 9px;
  margin-right: 7px;
  font-size: 0.78rem;
  font-weight: 600;
}
.rs-det-positive { color: var(--rs-positive-text); background: var(--rs-positive-bg); }
.rs-det-negative { color: var(--rs-negative-text); background: var(--rs-negative-bg); }
.rs-det-neutral { color: var(--rs-neutral-text); background: var(--rs-neutral-bg); }
.rs-det-text { white-space: pre-wrap; line-height: 1.55; }
@media (prefers-reduced-motion: reduce) {
  .rs-det-card { animation: none !important; transition: none !important; }
}
</style>
"""


def _display_review(review):
    review_id = html.escape(str(review["review_id"]))
    product = str(review.get("product_name") or "").strip() or "Unnamed product"
    product = html.escape(product)
    review_date = review.get("review_date")
    date_text = (
        f" · {html.escape(str(review_date))}"
        if review_date
        else ""
    )
    sentiment = str(review.get("sentiment") or "Neutral")
    sentiment_class = sentiment.lower()
    if sentiment_class not in {"positive", "negative", "neutral"}:
        sentiment_class = "neutral"
    polarity = review.get("polarity")
    polarity_text = f"{float(polarity):.3f}" if polarity is not None else "—"
    text = html.escape(str(review.get("text") or ""))
    st.markdown(
        f"""
        <div class="rs-det-card">
          <div class="rs-det-meta">#{review_id} · {product}{date_text}</div>
          <div>
            <span class="rs-det-sentiment rs-det-{sentiment_class}">{html.escape(sentiment)}</span>
            <span class="rs-det-meta">Polarity {html.escape(polarity_text)}</span>
          </div>
          <div class="rs-det-text">{text}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _run_search(api_url, headers, params, handle_unauthorized):
    try:
        evidence_response = requests.get(
            f"{api_url}/review-detective/evidence",
            params=params,
            headers=headers,
            timeout=15,
        )
        if evidence_response.status_code == 401:
            handle_unauthorized()
            return None
        if evidence_response.status_code != 200:
            if evidence_response.status_code == 404:
                st.warning("That batch is unavailable.")
            else:
                st.warning("Could not find evidence. Please try again.")
            return None

        evidence = evidence_response.json()
        result = {"evidence": evidence, "causes": None, "cause_error": None}
        if evidence.get("total_matched", 0) < 3:
            result["cause_message"] = (
                "Not enough matching reviews to suggest causes "
                f"(found {evidence.get('total_matched', 0)}). Add more reviews first."
            )
            return result

        try:
            causes_response = requests.post(
                f"{api_url}/review-detective/causes",
                json=params,
                headers=headers,
                timeout=60,
            )
        except requests.RequestException:
            result["cause_error"] = (
                "Possible causes are temporarily unavailable. Your evidence is shown."
            )
            return result
        if causes_response.status_code == 401:
            handle_unauthorized()
            return None
        if causes_response.status_code == 200:
            causes = causes_response.json()
            result["causes"] = causes
            result["cause_message"] = causes.get("message")
            result["cause_error"] = causes.get("ai_error")
        elif causes_response.status_code == 503:
            result["cause_error"] = (
                "AI is not configured. Add LLM_API_KEY to backend/.env."
            )
        elif causes_response.status_code == 404:
            result["cause_error"] = "That batch is unavailable."
        else:
            result["cause_error"] = (
                "Possible causes are temporarily unavailable. Your evidence is shown."
            )
        return result
    except requests.RequestException:
        st.warning("Could not reach Review Detective. Please try again.")
        return None


def render_review_detective(api_url, auth_headers, handle_unauthorized):
    active_batch_name = (
        st.session_state.get("selected_batch_name")
        if st.session_state.get("selected_batch_id")
        else None
    )
    render_header(
        "Review Detective",
        "Review Detective",
        icon="🔎",
        active_batch_name=active_batch_name,
    )
    st.markdown(_CARD_STYLES, unsafe_allow_html=True)
    st.caption(
        "Causes are AI suggestions tied to the review IDs shown. "
        "Sentiment labels come from TextBlob."
    )

    batch_labels = {"All batches": None}
    active_batch_id = st.session_state.get("selected_batch_id")
    if active_batch_id:
        batch_name = st.session_state.get("selected_batch_name") or "Active batch"
        batch_labels[f"{batch_name} (#{active_batch_id})"] = active_batch_id
    batch_options = list(batch_labels)
    default_batch = next(
        (label for label, batch_id in batch_labels.items() if batch_id == active_batch_id),
        batch_options[0],
    )

    with st.form("review_detective_search"):
        product_filter = st.selectbox(
            "Product",
            ["Any product", "Exact product name"],
            key="review_detective_product_filter",
        )
        product_name = ""
        if product_filter == "Exact product name":
            product_name = st.text_input(
                "Exact product name",
                placeholder="Enter the product name",
                key="review_detective_product_name",
            )
        topic = st.text_input(
            "Topic",
            placeholder="Complaint topic, for example delivery, battery, quality",
            key="review_detective_topic",
        )
        selected_batch = st.selectbox(
            "Batch",
            batch_options,
            index=batch_options.index(default_batch),
            key="review_detective_batch",
        )
        submitted = st.form_submit_button("Find evidence")

    if submitted:
        normalized_product = product_name.strip()
        normalized_topic = topic.strip()
        if not normalized_product and not normalized_topic:
            st.warning("Choose a product or enter a topic.")
            st.session_state.pop("review_detective_result", None)
        else:
            params = {
                "product_name": normalized_product or None,
                "topic": normalized_topic or None,
                "batch_id": batch_labels[selected_batch],
            }
            st.session_state.pop("review_detective_result", None)
            result = _run_search(
                api_url,
                auth_headers(),
                params,
                handle_unauthorized,
            )
            if result is not None:
                st.session_state["review_detective_result"] = result

    result = st.session_state.get("review_detective_result")
    if not result:
        return

    evidence = result["evidence"]
    total_matched = evidence.get("total_matched", 0)
    if total_matched == 0:
        st.info("No matching reviews found.")
        return

    st.markdown(f"**{total_matched} matching reviews**")
    keyword_counts = evidence.get("keyword_counts") or {}
    if keyword_counts:
        counts_text = ", ".join(
            f"{html.escape(str(word))}: {count}"
            for word, count in keyword_counts.items()
        )
        st.caption(f"Keyword counts: {counts_text}")

    evidence_column, causes_column = st.columns(2)
    with evidence_column:
        st.markdown("### Evidence")
        for review in evidence.get("reviews", []):
            _display_review(review)

    with causes_column:
        st.markdown("### Possible causes (from these reviews)")
        if result.get("cause_message"):
            st.info(result["cause_message"])
        if result.get("cause_error"):
            st.warning(result["cause_error"])
        causes_body = result.get("causes") or {}
        for cause in causes_body.get("causes", []):
            with st.container(border=True):
                st.markdown("**Possible cause from these reviews**")
                st.text(cause.get("cause", ""))
                cited_ids = ", ".join(
                    f"#{review_id}" for review_id in cause.get("review_ids", [])
                )
                st.caption(f"Evidence: {cited_ids}")
        if causes_body.get("ai_error") and not result.get("cause_error"):
            st.warning(causes_body["ai_error"])
