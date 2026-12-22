import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from components.theme import get_theme_tokens, hex_rgba, plotly_layout


def build_dashboard_insights(metrics, products):
    total_reviews = metrics["total_reviews"]
    if total_reviews == 0:
        return []

    breakdown = metrics["sentiment_breakdown"]
    insights = [
        "Positive sentiment accounts for "
        f"{breakdown.get('Positive', 0) / total_reviews * 100:.1f}% of reviews."
    ]

    if breakdown.get("Positive", 0) + breakdown.get("Negative", 0) + breakdown.get("Neutral", 0):
        insights.append(f"Average polarity is {metrics['avg_polarity']:.2f}.")

    if products:
        top_product = products[0]
        insights.append(
            f"{top_product['product_name']} has the highest review volume "
            f"({top_product['total']} reviews)."
        )

        eligible = [product for product in products if product["total"] >= 5]
        if eligible:
            most_negative = sorted(
                eligible,
                key=lambda product: (
                    -product["negative"] / product["total"],
                    product["product_name"].casefold(),
                ),
            )[0]
            negative_share = most_negative["negative"] / most_negative["total"] * 100
            insights.append(
                f"{most_negative['product_name']} has the highest negative share among "
                f"products with 5 or more reviews ({negative_share:.1f}%, "
                f"{most_negative['negative']} negative reviews)."
            )

    daily_data = metrics.get("daily_data") or []
    if daily_data:
        daily_counts = [int(day["count"]) for day in daily_data]
        latest_count = daily_counts[-1]
        daily_average = sum(daily_counts) / len(daily_counts)
        if latest_count > daily_average:
            comparison = "above"
        elif latest_count < daily_average:
            comparison = "below"
        else:
            comparison = "equal to"
        insights.append(
            f"The latest day recorded {latest_count} reviews, {comparison} the "
            f"7-day daily average of {daily_average:.1f}."
        )

    return insights[:5]


def _render_sentiment_distribution(metrics, theme):
    tokens = get_theme_tokens(theme)
    labels = ["Positive", "Neutral", "Negative"]
    breakdown = metrics["sentiment_breakdown"]
    counts = [int(breakdown.get(label, 0)) for label in labels]
    total_reviews = metrics["total_reviews"]
    shares = [count / total_reviews * 100 for count in counts]
    figure = go.Figure(go.Pie(
        labels=labels,
        values=counts,
        customdata=[[share] for share in shares],
        hole=0.58,
        sort=False,
        marker={"colors": [tokens["positive"], tokens["neutral"], tokens["negative"]]},
        texttemplate="%{label}<br>%{value} (%{customdata[0]:.1f}%)",
        hovertemplate="%{label}: %{value} (%{customdata[0]:.1f}%)<extra></extra>",
    ))
    figure.update_layout(showlegend=False, margin={"t": 16, "b": 16, "l": 16, "r": 16})
    st.plotly_chart(plotly_layout(figure, theme), use_container_width=True)


def _render_activity(metrics, theme):
    tokens = get_theme_tokens(theme)
    daily_data = metrics.get("daily_data") or []
    dates = [day["date"] for day in daily_data]
    counts = [int(day["count"]) for day in daily_data]
    figure = go.Figure(go.Scatter(
        x=dates,
        y=counts,
        mode="lines+markers",
        line={"color": tokens["primary"], "width": 2.5},
        marker={"color": tokens["blue"], "size": 7},
        fill="tozeroy",
        fillcolor=hex_rgba(tokens["primary"], 0.12 if theme == "light" else 0.22),
        hovertemplate="%{x}<br>%{y} reviews<extra></extra>",
    ))
    figure.update_layout(
        showlegend=False,
        margin={"t": 16, "b": 16, "l": 16, "r": 16},
        xaxis={"showgrid": False},
        yaxis={"rangemode": "tozero"},
    )
    st.plotly_chart(plotly_layout(figure, theme), use_container_width=True)


def _render_sentiment_comparison(metrics, theme):
    tokens = get_theme_tokens(theme)
    labels = ["Positive", "Negative", "Neutral"]
    breakdown = metrics["sentiment_breakdown"]
    counts = [int(breakdown.get(label, 0)) for label in labels]
    figure = go.Figure(go.Bar(
        x=labels,
        y=counts,
        marker_color=[tokens["positive"], tokens["negative"], tokens["neutral"]],
        text=counts,
        textposition="outside",
        hovertemplate="%{x}: %{y}<extra></extra>",
    ))
    figure.update_layout(
        showlegend=False,
        margin={"t": 16, "b": 16, "l": 16, "r": 16},
        xaxis={"showgrid": False},
        yaxis={"rangemode": "tozero"},
    )
    st.plotly_chart(plotly_layout(figure, theme), use_container_width=True)


def _render_product_sentiment(product_payload, theme):
    tokens = get_theme_tokens(theme)
    products = product_payload["products"]
    product_names = [
        f"{product['product_name']} (low sample)" if product["low_sample"]
        else product["product_name"]
        for product in products
    ]
    figure = go.Figure()
    for label, key, color in (
        ("Positive", "positive", tokens["positive"]),
        ("Neutral", "neutral", tokens["neutral"]),
        ("Negative", "negative", tokens["negative"]),
    ):
        values = [int(product[key]) for product in products]
        figure.add_trace(go.Bar(
            name=label,
            x=values,
            y=product_names,
            orientation="h",
            marker_color=color,
            hovertemplate=f"{label}: %{{x}}<extra></extra>",
        ))
    figure.update_layout(
        barmode="stack",
        margin={"t": 16, "b": 16, "l": 16, "r": 16},
        xaxis={"rangemode": "tozero", "title": "Reviews"},
        yaxis={"categoryorder": "array", "categoryarray": product_names[::-1]},
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02},
    )
    st.plotly_chart(plotly_layout(figure, theme), use_container_width=True)
    st.caption("Products with fewer than 5 reviews are marked low sample.")


def _render_report(metrics, products):
    breakdown = metrics["sentiment_breakdown"]
    total_reviews = metrics["total_reviews"]
    sentiment_rows = [
        {
            "Sentiment": label,
            "Count": int(breakdown.get(label, 0)),
            "Percent": (
                round(int(breakdown.get(label, 0)) * 100 / total_reviews, 1)
                if total_reviews else 0.0
            ),
        }
        for label in ("Positive", "Negative", "Neutral")
    ]
    product_rows = [
        {
            "Product": product["product_name"],
            "Total": product["total"],
            "Positive": product["positive"],
            "Negative": product["negative"],
            "Neutral": product["neutral"],
            "Average Polarity": product["avg_polarity"],
            "Low Sample": product["low_sample"],
        }
        for product in products
    ]
    activity_rows = [
        {"Date": day["date"], "Reviews": int(day["count"])}
        for day in (metrics.get("daily_data") or [])
    ]

    with st.expander("Detailed Analytics Report", expanded=False):
        st.markdown("**Sentiment breakdown**")
        st.dataframe(pd.DataFrame(sentiment_rows), hide_index=True, use_container_width=True)
        st.markdown("**Top products by sentiment**")
        st.dataframe(pd.DataFrame(product_rows), hide_index=True, use_container_width=True)
        st.markdown("**Review activity by day**")
        st.dataframe(pd.DataFrame(activity_rows), hide_index=True, use_container_width=True)
        if st.button("Open BI Reports", key="dashboard_open_bi_reports"):
            st.session_state["active_menu"] = "BI Reports"
            st.rerun()


def render_dashboard(metrics, product_payload, batch_id, batch_name, theme):
    if metrics is None:
        st.warning("Dashboard metrics are unavailable right now.")
        if product_payload is None:
            st.caption("Product sentiment is unavailable right now.")
        return

    total_reviews = int(metrics["total_reviews"])
    breakdown = metrics["sentiment_breakdown"]
    positive_count = int(breakdown.get("Positive", 0))
    products = product_payload.get("products", []) if product_payload else []
    product_unavailable = product_payload is None

    if batch_id is not None:
        st.caption(
            f"Review metrics and product sentiment are for {batch_name}. "
            "Total Batches remains your account-wide total."
        )

    kpi_columns = st.columns(4, gap="medium")
    kpi_values = (
        ("Total Reviews", f"{total_reviews:,}"),
        ("Total Batches", f"{int(metrics['total_batches']):,}"),
        (
            "Average Polarity",
            f"{metrics['avg_polarity']:.2f}" if total_reviews else "—",
        ),
        (
            "Positive Sentiment",
            f"{positive_count / total_reviews * 100:.1f}%" if total_reviews else "—",
        ),
    )
    for column, (label, value) in zip(kpi_columns, kpi_values):
        with column:
            st.metric(label, value)

    if total_reviews == 0:
        with st.container(border=True):
            st.markdown("### No reviews yet")
            st.write("Go to Single Analysis or Batch Processing to add reviews.")
            if st.button("Go to Single Analysis", key="dashboard_empty_single_analysis"):
                st.session_state["active_menu"] = "Single Analysis"
                st.rerun()

    if total_reviews > 0:
        with st.container(border=True):
            st.markdown("### Sentiment Distribution")
            _render_sentiment_distribution(metrics, theme)

        daily_data = metrics.get("daily_data") or []
        if daily_data:
            with st.container(border=True):
                st.markdown("### Review Activity Timeline")
                _render_activity(metrics, theme)

        if total_reviews > 0:
            with st.container(border=True):
                st.markdown("### Sentiment Comparison")
                _render_sentiment_comparison(metrics, theme)

        if products:
            with st.container(border=True):
                st.markdown("### Top Products by Sentiment")
                st.caption("Top products by review volume")
                _render_product_sentiment(product_payload, theme)
        elif product_unavailable:
            st.caption("Product sentiment is unavailable right now.")

    with st.container(border=True):
        st.markdown("### Key Insights")
        insights = build_dashboard_insights(metrics, products)
        if insights:
            for insight in insights:
                st.write(insight)
        else:
            st.caption("No insights yet. Add reviews to see insights.")

    _render_report(metrics, products)

    if product_unavailable and total_reviews == 0:
        st.caption("Product sentiment is unavailable right now.")
