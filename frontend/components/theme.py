import json

import streamlit as st
from plotly.graph_objects import Figure
from streamlit.components.v1 import html as components_html


THEME_MODES = ("light", "dark", "system")

THEME_TOKENS = {
    "light": {
        "background": "#F5F6FF",
        "card": "#FFFFFF",
        "border": "#E2E8F0",
        "text": "#101A35",
        "muted": "#64748B",
        "primary": "#6545F5",
        "primary_hover": "#5438DC",
        "blue": "#3978F6",
        "violet": "#7C3AED",
        "teal": "#0F766E",
        "positive": "#10B981",
        "negative": "#EF4444",
        "neutral": "#F59E0B",
        "positive_text": "#047857",
        "negative_text": "#DC2626",
        "neutral_text": "#B45309",
        "sidebar": "#101A35",
        "sidebar_secondary": "#1A2748",
        "sidebar_muted": "#CBD5E1",
        "subtle": "#EEF2FF",
        "positive_bg": "#ECFDF5",
        "positive_border": "#A7F3D0",
        "negative_bg": "#FFF1F2",
        "negative_border": "#FECDD3",
        "neutral_bg": "#FFFBEB",
        "neutral_border": "#FDE68A",
        "ai_bg": "#FAF8FF",
        "assistant_user_bg": "#EEF2FF",
        "assistant_assistant_bg": "#F8FAFC",
        "assistant_error_bg": "#FFF1F2",
        "assistant_header_start": "#101A35",
        "assistant_header_end": "#7C3AED",
        "assistant_launcher_start": "#7C3AED",
        "assistant_launcher_hover_start": "#6D28D9",
        "assistant_launcher_end": "#3978F6",
        "auth_gradient": "linear-gradient(145deg, #EEF2FF 0%, #F5F3FF 58%, #FFFFFF 100%)",
        "auth_border": "#E0E7FF",
        "focus_ring": "rgba(101,69,245,.14)",
        "shadow": "0 8px 24px rgba(15,23,42,.06)",
        "shadow_strong": "0 16px 48px rgba(15,23,42,.2)",
        "color_scheme": "light",
    },
    "dark": {
        "background": "#0B1226",
        "card": "#141C33",
        "border": "#24304F",
        "text": "#E5E9F5",
        "muted": "#94A3B8",
        "primary": "#6545F5",
        "primary_hover": "#765DF7",
        "blue": "#3978F6",
        "violet": "#A78BFA",
        "teal": "#2DD4BF",
        "positive": "#10B981",
        "negative": "#EF4444",
        "neutral": "#F59E0B",
        "positive_text": "#34D399",
        "negative_text": "#F87171",
        "neutral_text": "#FBBF24",
        "sidebar": "#0B1226",
        "sidebar_secondary": "#141C33",
        "sidebar_muted": "#94A3B8",
        "subtle": "#20284A",
        "positive_bg": "#12392F",
        "positive_border": "#17644D",
        "negative_bg": "#421F31",
        "negative_border": "#713047",
        "neutral_bg": "#3A3020",
        "neutral_border": "#66502B",
        "ai_bg": "#1D1935",
        "assistant_user_bg": "#20284A",
        "assistant_assistant_bg": "#101A35",
        "assistant_error_bg": "#421F31",
        "assistant_header_start": "#0B1226",
        "assistant_header_end": "#4C2B91",
        "assistant_launcher_start": "#6545F5",
        "assistant_launcher_hover_start": "#765DF7",
        "assistant_launcher_end": "#3978F6",
        "auth_gradient": "linear-gradient(145deg, #101A35 0%, #141C33 58%, #0B1226 100%)",
        "auth_border": "#24304F",
        "focus_ring": "rgba(101,69,245,.3)",
        "shadow": "0 8px 24px rgba(0,0,0,.22)",
        "shadow_strong": "0 16px 48px rgba(0,0,0,.42)",
        "color_scheme": "dark",
    },
}


def normalize_theme_mode(mode):
    return mode if mode in THEME_MODES else "light"


def read_theme_mode(cookies):
    return normalize_theme_mode(cookies.get("rs_theme"))


def resolve_theme(mode, cookies):
    mode = normalize_theme_mode(mode)
    if mode != "system":
        return mode

    resolved = cookies.get("rs_theme_resolved")
    return resolved if resolved in ("light", "dark") else "light"


def initialize_theme_state():
    if "theme_mode" not in st.session_state:
        st.session_state["theme_mode"] = read_theme_mode(st.context.cookies)
    else:
        st.session_state["theme_mode"] = normalize_theme_mode(
            st.session_state["theme_mode"]
        )
    if "theme_switcher" not in st.session_state:
        st.session_state["theme_switcher"] = st.session_state["theme_mode"]
    if "theme_switcher_mode" not in st.session_state:
        st.session_state["theme_switcher_mode"] = st.session_state["theme_mode"]
    return st.session_state["theme_mode"]


def get_theme_tokens(theme):
    resolved = theme if theme in THEME_TOKENS else "light"
    return THEME_TOKENS[resolved]


def sentiment_colors(theme):
    tokens = get_theme_tokens(theme)
    return {
        "Positive": tokens["positive"],
        "Negative": tokens["negative"],
        "Neutral": tokens["neutral"],
    }


def hex_rgba(color, alpha):
    red = int(color[1:3], 16)
    green = int(color[3:5], 16)
    blue = int(color[5:7], 16)
    return f"rgba({red},{green},{blue},{alpha})"


def plotly_layout(figure: Figure, theme):
    tokens = get_theme_tokens(theme)
    axis = {
        "color": tokens["muted"],
        "gridcolor": tokens["border"],
        "linecolor": tokens["border"],
        "zerolinecolor": tokens["border"],
        "tickfont": {"color": tokens["muted"]},
        "title": {"font": {"color": tokens["muted"]}},
    }
    figure.update_layout(
        paper_bgcolor=tokens["card"],
        plot_bgcolor=tokens["card"],
        font={"family": "Inter", "color": tokens["text"]},
        colorway=[
            tokens["positive"],
            tokens["neutral"],
            tokens["negative"],
            tokens["blue"],
            tokens["primary"],
        ],
        xaxis=axis,
        yaxis=axis,
        legend={"font": {"color": tokens["muted"]}},
        hoverlabel={
            "bgcolor": tokens["card"],
            "bordercolor": tokens["border"],
            "font": {"color": tokens["text"]},
        },
        polar={
            "bgcolor": tokens["card"],
            "radialaxis": {
                "gridcolor": tokens["border"],
                "linecolor": tokens["border"],
                "tickfont": {"color": tokens["muted"]},
            },
            "angularaxis": {
                "gridcolor": tokens["border"],
                "linecolor": tokens["border"],
                "tickfont": {"color": tokens["muted"]},
            },
        },
    )
    return figure


def write_theme_cookie(mode):
    mode = normalize_theme_mode(mode)
    serialized_mode = json.dumps(mode)
    script = f"""
    <script>
    (() => {{
      try {{
        const mode = {serialized_mode};
        const writeCookie = (name, value) => {{
          document.cookie = `${{name}}=${{value}}; path=/; max-age=31536000; SameSite=Lax`;
        }};
        writeCookie("rs_theme", mode);
        const resolved = mode === "system"
          ? (window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light")
          : mode;
        writeCookie("rs_theme_resolved", resolved);
      }} catch (_) {{}}
    }})();
    </script>
    """
    components_html(script, width=0, height=0, scrolling=False)
