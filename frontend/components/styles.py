import streamlit as st


TOKENS = {
    "background": "#F5F7FB",
    "card": "#FFFFFF",
    "sidebar": "#111827",
    "sidebar_secondary": "#1F2937",
    "indigo": "#4F46E5",
    "indigo_hover": "#4338CA",
    "teal": "#0F766E",
    "violet": "#7C3AED",
    "positive": "#059669",
    "negative": "#E11D48",
    "neutral": "#D97706",
    "text": "#1E293B",
    "muted": "#64748B",
    "border": "#E2E8F0",
    "subtle": "#EEF2FF",
}


_CSS_TEMPLATE = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
  --rs-background: __BACKGROUND__;
  --rs-card: __CARD__;
  --rs-sidebar: __SIDEBAR__;
  --rs-sidebar-secondary: __SIDEBAR_SECONDARY__;
  --rs-indigo: __INDIGO__;
  --rs-indigo-hover: __INDIGO_HOVER__;
  --rs-teal: __TEAL__;
  --rs-violet: __VIOLET__;
  --rs-positive: __POSITIVE__;
  --rs-negative: __NEGATIVE__;
  --rs-neutral: __NEUTRAL__;
  --rs-text: __TEXT__;
  --rs-muted: __MUTED__;
  --rs-border: __BORDER__;
  --rs-subtle: __SUBTLE__;
  --rs-shadow: 0 8px 24px rgba(15, 23, 42, .06);
  font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}

html, body, .stApp {
  background: var(--rs-background);
  color: var(--rs-text);
  font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}
.main .block-container {
  max-width: 1440px;
  padding: 2rem clamp(1.25rem, 3vw, 3rem) 3rem;
}
h1, h2, h3, h4, h5, h6, p, li, label {
  color: var(--rs-text);
  font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}
small, [data-testid="stCaptionContainer"] {
  color: var(--rs-muted);
}
hr {
  border: 0;
  border-top: 1px solid var(--rs-border);
}

/* Streamlit's sidebar test id scopes the shell without generated class names. */
[data-testid="stSidebar"] {
  background: var(--rs-sidebar);
  border-right: 1px solid rgba(255,255,255,.08);
}
[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
  background: var(--rs-sidebar);
}
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
  color: #F8FAFC;
}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
  color: #CBD5E1;
}
[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] > div {
  background: var(--rs-sidebar-secondary);
  border-color: rgba(255,255,255,.16);
  color: #F8FAFC;
}
[data-testid="stSidebar"] [data-testid="stSelectbox"] svg {
  fill: #F8FAFC;
}

/* Buttons use Streamlit's documented primary/secondary types. */
[data-testid="stButton"] button {
  min-height: 2.5rem;
  border-radius: 9px;
  font-weight: 600;
  transition: transform .16s ease, box-shadow .16s ease, background-color .16s ease;
}
[data-testid="stButton"] button[kind="secondary"] {
  background: var(--rs-card);
  color: var(--rs-text);
  border: 1px solid var(--rs-border);
}
[data-testid="stSidebar"] [data-testid="stButton"] button[kind="secondary"] {
  background: var(--rs-sidebar-secondary);
  color: #E2E8F0;
  border-color: rgba(255,255,255,.14);
}
[data-testid="stButton"] button[kind="primary"] {
  background: var(--rs-indigo);
  color: #FFFFFF;
  border: 1px solid var(--rs-indigo);
}
[data-testid="stButton"] button:hover {
  transform: translateY(-1px);
  box-shadow: 0 5px 14px rgba(15,23,42,.12);
}
[data-testid="stButton"] button[kind="primary"]:hover {
  background: var(--rs-indigo-hover);
  border-color: var(--rs-indigo-hover);
}
[data-testid="stSidebar"] [data-testid="stButton"] button[kind="secondary"]:hover {
  background: #374151;
}
.st-key-rs_sign_out button {
  color: var(--rs-negative) !important;
  border-color: rgba(225,29,72,.35) !important;
}
.st-key-rs_sign_out button:hover {
  background: #FFF1F2 !important;
}

/* Inputs, dataframes, and metrics remain legible on the light workspace. */
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stNumberInput"] input,
[data-testid="stSelectbox"] [data-baseweb="select"] > div {
  background: var(--rs-card);
  color: var(--rs-text);
  border-color: var(--rs-border);
  border-radius: 9px;
}
[data-testid="stTextInput"] input:focus,
[data-testid="stTextArea"] textarea:focus,
[data-testid="stNumberInput"] input:focus {
  border-color: var(--rs-indigo);
  box-shadow: 0 0 0 3px rgba(79,70,229,.12);
}
[data-testid="metric-container"] {
  background: var(--rs-card);
  border: 1px solid var(--rs-border);
  border-radius: 14px;
  box-shadow: var(--rs-shadow);
  padding: 1rem 1.15rem;
}
[data-testid="stMetricLabel"] { color: var(--rs-muted); }
[data-testid="stMetricValue"] { color: var(--rs-text); }
[data-testid="stDataFrame"] {
  border: 1px solid var(--rs-border);
  border-radius: 12px;
  overflow: hidden;
}
[data-testid="stAlert"] { border-radius: 10px; }
[data-testid="stFileUploader"] > div {
  background: var(--rs-card);
  border: 1px dashed #A5B4FC;
  border-radius: 12px;
}

/* ReviewSense-owned shell components. */
.rs-card, .rs-kpi, .rs-ai-card, .rs-drawer, .panel, .kpi-card, .prod-card,
.ban-card, .safe-card, .aspect-row, .set-panel, .auth-outer {
  background: var(--rs-card);
  border: 1px solid var(--rs-border);
  border-radius: 14px;
  box-shadow: var(--rs-shadow);
  color: var(--rs-text);
  animation: rs-enter .22s ease-out both;
}
.rs-card, .rs-kpi, .rs-ai-card, .rs-drawer, .panel, .kpi-card, .prod-card,
.ban-card, .safe-card, .aspect-row, .set-panel {
  padding: 1.1rem 1.25rem;
  margin-bottom: 1rem;
}
.rs-kpi, .kpi-card { min-height: 112px; }
.rs-ai-card {
  border-left: 4px solid var(--rs-violet);
  background-color: #FAF8FF;
}
.rs-ai-label {
  color: var(--rs-violet);
  font-size: .72rem;
  font-weight: 700;
  letter-spacing: .08em;
  text-transform: uppercase;
}
.rs-badge, .badge, .trend-up, .trend-dn, .trend-st, .chip {
  display: inline-flex;
  align-items: center;
  border-radius: 999px;
  padding: .2rem .65rem;
  font-size: .76rem;
  font-weight: 600;
}
.rs-badge-positive, .badge-pos, .trend-up {
  color: var(--rs-positive);
  background: #ECFDF5;
  border: 1px solid #A7F3D0;
}
.rs-badge-negative, .badge-neg, .badge-ban, .trend-dn {
  color: var(--rs-negative);
  background: #FFF1F2;
  border: 1px solid #FECDD3;
}
.rs-badge-neutral, .badge-neu, .trend-st {
  color: var(--rs-neutral);
  background: #FFFBEB;
  border: 1px solid #FDE68A;
}
.badge-hot, .badge-low {
  color: var(--rs-neutral);
  background: #FFFBEB;
  border: 1px solid #FDE68A;
}
.page-header {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 0 0 1rem;
  margin-bottom: 1.4rem;
  border-bottom: 1px solid var(--rs-border);
}
.page-header-title, .rs-page-title {
  color: var(--rs-text);
  font-size: 1.45rem;
  font-weight: 750;
  line-height: 1.25;
}
.page-header-icon { font-size: 1.4rem; }
.page-header-sub, .rs-page-subtitle {
  color: var(--rs-muted);
  font-size: .9rem;
  margin-top: .25rem;
}
.rs-page-batch {
  margin-left: auto;
  padding: .45rem .7rem;
  border: 1px solid var(--rs-border);
  border-radius: 9px;
  color: var(--rs-muted);
  background: var(--rs-card);
}
.rs-auth-brand {
  background: linear-gradient(145deg, #EEF2FF 0%, #F5F3FF 58%, #FFFFFF 100%);
  border: 1px solid #E0E7FF;
  border-radius: 20px;
  min-height: 460px;
  padding: clamp(2rem, 5vw, 4rem);
  display: flex;
  flex-direction: column;
  justify-content: center;
  box-shadow: var(--rs-shadow);
}
.rs-auth-brand h1 { font-size: clamp(2rem, 4vw, 3.2rem); letter-spacing: -.04em; }
.rs-auth-feature {
  padding: .55rem 0;
  color: var(--rs-text);
}
.rs-auth-card { padding: clamp(1.25rem, 3vw, 2rem); }
.rs-sidebar-brand {
  padding: 1.1rem .75rem 1.25rem;
  border-bottom: 1px solid rgba(255,255,255,.12);
  margin-bottom: .8rem;
}
.rs-sidebar-brand strong { display: block; color: #FFFFFF; font-size: 1.1rem; }
.rs-sidebar-brand span { color: #CBD5E1; font-size: .78rem; }
.rs-nav-heading {
  color: #94A3B8;
  font-size: .67rem;
  font-weight: 700;
  letter-spacing: .12em;
  margin: .8rem .25rem .25rem;
}
.rs-user-block {
  background: var(--rs-sidebar-secondary);
  border: 1px solid rgba(255,255,255,.12);
  border-radius: 10px;
  color: #F8FAFC;
  margin: 1rem 0 .45rem;
  padding: .7rem .8rem;
}
.rs-user-block small { color: #CBD5E1; }
.rs-assistant-brand {
  background: linear-gradient(135deg, var(--rs-violet), var(--rs-indigo));
  color: #FFFFFF;
}
.rs-drawer { animation: rs-enter .18s ease-out both; }

/* Legacy page classes retained and restyled for pages not yet redesigned. */
.panel-title, .kpi-label, .set-title, .tbl-header, .sdiv-label {
  color: var(--rs-muted);
}
.kpi-val, .big-num { color: var(--rs-indigo); }
.prod-score-ring { color: var(--rs-text); }
.sbar-pos { background: var(--rs-positive); }
.sbar-neu { background: var(--rs-neutral); }
.sbar-neg { background: var(--rs-negative); }
.sdiv-line { background: var(--rs-border) !important; }
.aspect-fill { background: var(--rs-indigo) !important; box-shadow: none !important; }
.brow, .url-chip, .plat-pill, .filter-bar, .tbl-header {
  background: var(--rs-card);
  border-color: var(--rs-border);
  color: var(--rs-text);
}
.brow-active { background: #ECFDF5 !important; }
.ban-card { background-color: #FFF7F8; border-color: #FECDD3; }
.safe-card { background-color: #F0FDF4; border-color: #A7F3D0; }
.astep { background: #F5F3FF; border: 1px solid #E9D5FF; }
.astep-n { background-color: var(--rs-indigo); }
.dz-orange { background: #FFFBEB; border-color: #FDE68A; }
.dz-red { background: #FFF1F2; border-color: #FECDD3; }
.chip { background: var(--rs-subtle); border: 1px solid #C7D2FE; color: var(--rs-indigo); }
.glow-purple { color: var(--rs-violet); text-shadow: none; }
.glow-cyan { color: var(--rs-teal); text-shadow: none; }
.glow-green { color: var(--rs-positive); text-shadow: none; }
[style*="color:#f1f5f9"], [style*="color: #f1f5f9"],
[style*="color:#e2e8f0"], [style*="color: #e2e8f0"] {
  color: var(--rs-text) !important;
}
[style*="color:#a78bfa"], [style*="color: #a78bfa"] {
  color: var(--rs-indigo) !important;
}
[style*="color:#22d3ee"], [style*="color: #22d3ee"] {
  color: var(--rs-teal) !important;
}
[style*="color:#34d399"], [style*="color: #34d399"],
[style*="color:#10b981"], [style*="color: #10b981"] {
  color: var(--rs-positive) !important;
}
[style*="color:#f87171"], [style*="color: #f87171"],
[style*="color:#ef4444"], [style*="color: #ef4444"] {
  color: var(--rs-negative) !important;
}
[style*="color:#818cf8"], [style*="color: #818cf8"],
[style*="color:#6366f1"], [style*="color: #6366f1"] {
  color: var(--rs-neutral) !important;
}
[style*="linear-gradient(135deg,#0c0c1a"] {
  background: var(--rs-card) !important;
  border-color: var(--rs-border) !important;
}
[style*="linear-gradient(90deg,#ef4444"] {
  background: var(--rs-negative) !important;
  box-shadow: none !important;
}

@keyframes rs-enter {
  from { opacity: 0; transform: translateY(5px); }
  to { opacity: 1; transform: translateY(0); }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: .01ms !important;
    animation-iteration-count: 1 !important;
    scroll-behavior: auto !important;
    transition-duration: .01ms !important;
  }
}
@media (max-width: 760px) {
  .main .block-container { padding: 1.1rem 1rem 2rem; }
  .rs-page-batch { margin: .5rem 0 0; }
}
"""


def apply_styles():
    css = _CSS_TEMPLATE
    for token, value in TOKENS.items():
        css = css.replace(f"__{token.upper()}__", value)
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
