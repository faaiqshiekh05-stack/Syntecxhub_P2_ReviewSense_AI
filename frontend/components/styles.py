import streamlit as st

from components.theme import THEME_TOKENS, resolve_theme


_CSS_TEMPLATE = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
  --rs-background: __BACKGROUND__;
  --rs-card: __CARD__;
  --rs-border: __BORDER__;
  --rs-text: __TEXT__;
  --rs-muted: __MUTED__;
  --rs-indigo: __PRIMARY__;
  --rs-indigo-hover: __PRIMARY_HOVER__;
  --rs-blue: __BLUE__;
  --rs-positive: __POSITIVE__;
  --rs-negative: __NEGATIVE__;
  --rs-neutral: __NEUTRAL__;
  --rs-positive-text: __POSITIVE_TEXT__;
  --rs-negative-text: __NEGATIVE_TEXT__;
  --rs-neutral-text: __NEUTRAL_TEXT__;
  --rs-sidebar: __SIDEBAR__;
  --rs-sidebar-secondary: __SIDEBAR_SECONDARY__;
  --rs-sidebar-muted: __SIDEBAR_MUTED__;
  --rs-teal: __TEAL__;
  --rs-violet: __VIOLET__;
  --rs-subtle: __SUBTLE__;
  --rs-positive-bg: __POSITIVE_BG__;
  --rs-positive-border: __POSITIVE_BORDER__;
  --rs-negative-bg: __NEGATIVE_BG__;
  --rs-negative-border: __NEGATIVE_BORDER__;
  --rs-neutral-bg: __NEUTRAL_BG__;
  --rs-neutral-border: __NEUTRAL_BORDER__;
  --rs-ai-bg: __AI_BG__;
  --rs-assistant-user-bg: __ASSISTANT_USER_BG__;
  --rs-assistant-assistant-bg: __ASSISTANT_ASSISTANT_BG__;
  --rs-assistant-error-bg: __ASSISTANT_ERROR_BG__;
  --rs-assistant-header-start: __ASSISTANT_HEADER_START__;
  --rs-assistant-header-end: __ASSISTANT_HEADER_END__;
  --rs-assistant-launcher-start: __ASSISTANT_LAUNCHER_START__;
  --rs-assistant-launcher-hover-start: __ASSISTANT_LAUNCHER_HOVER_START__;
  --rs-assistant-launcher-end: __ASSISTANT_LAUNCHER_END__;
  --rs-auth-gradient: __AUTH_GRADIENT__;
  --rs-auth-border: __AUTH_BORDER__;
  --rs-focus-ring: __FOCUS_RING__;
  --rs-shadow: __SHADOW__;
  --rs-shadow-strong: __SHADOW_STRONG__;
  color-scheme: __COLOR_SCHEME__;
  font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}

html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
  background: var(--rs-background);
  color: var(--rs-text);
  font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}
[data-testid="stHeader"] {
  background: var(--rs-background);
}
.main, .main .block-container {
  color: var(--rs-text);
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
  border-right: 1px solid color-mix(in srgb, var(--rs-sidebar-muted) 18%, var(--rs-sidebar));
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
  color: var(--rs-sidebar-muted);
}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
  color: var(--rs-sidebar-muted);
}
[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] > div {
  background: var(--rs-sidebar-secondary);
  border-color: color-mix(in srgb, var(--rs-sidebar-muted) 28%, var(--rs-sidebar-secondary));
  color: var(--rs-sidebar-muted);
}
[data-testid="stSidebar"] [data-testid="stSelectbox"] svg {
  fill: var(--rs-sidebar-muted);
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
  color: var(--rs-sidebar-muted);
  border-color: color-mix(in srgb, var(--rs-sidebar-muted) 24%, var(--rs-sidebar-secondary));
}
[data-testid="stButton"] button[kind="primary"] {
  background: var(--rs-indigo);
  color: var(--rs-background);
  border: 1px solid var(--rs-indigo);
}
[data-testid="stButton"] button:hover {
  transform: translateY(-1px);
  box-shadow: var(--rs-shadow);
}
[data-testid="stButton"] button[kind="primary"]:hover {
  background: var(--rs-indigo-hover);
  border-color: var(--rs-indigo-hover);
}
[data-testid="stSidebar"] [data-testid="stButton"] button[kind="secondary"]:hover {
  background: var(--rs-sidebar-secondary);
}
.st-key-rs_sign_out button {
  color: var(--rs-negative) !important;
  border-color: var(--rs-negative-border) !important;
}
.st-key-rs_sign_out button:hover {
  background: var(--rs-negative-bg) !important;
}

/* Inputs, dataframes, and metrics follow the active theme. */
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stNumberInput"] input,
[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div {
  background: var(--rs-card);
  color: var(--rs-text);
  border-color: var(--rs-border);
  border-radius: 9px;
}
[data-testid="stTextInput"] input:focus,
[data-testid="stTextArea"] textarea:focus,
[data-testid="stNumberInput"] input:focus,
[data-testid="stSelectbox"] [data-baseweb="select"] > div:focus-within,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div:focus-within {
  border-color: var(--rs-indigo);
  box-shadow: 0 0 0 3px var(--rs-focus-ring);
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
[data-testid="stMetricDelta"] { color: var(--rs-positive-text); }
[data-testid="stDataFrame"] {
  border: 1px solid var(--rs-border);
  border-radius: 12px;
  overflow: hidden;
}
[data-testid="stAlert"] { border-radius: 10px; }
[data-testid="stFileUploader"] > div {
  background: var(--rs-card);
  border: 1px dashed var(--rs-border);
  border-radius: 12px;
}
[data-testid="stSlider"] [role="slider"] {
  background: var(--rs-indigo);
  border-color: var(--rs-indigo);
}
[data-testid="stSlider"] [data-testid="stTickBar"] {
  background: var(--rs-border);
}
[data-testid="stTabs"] button[role="tab"] {
  color: var(--rs-muted);
}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
  color: var(--rs-indigo);
  border-bottom-color: var(--rs-indigo);
}
[data-testid="stExpander"] {
  background: var(--rs-card);
  border-color: var(--rs-border);
  color: var(--rs-text);
}
[data-testid="stExpander"] summary,
[data-testid="stExpander"] [data-testid="stMarkdownContainer"] {
  color: var(--rs-text);
}
[data-testid="stAlert"] {
  background: var(--rs-card);
  border-color: var(--rs-border);
  color: var(--rs-text);
}
[data-testid="stAlert"] [data-testid="stMarkdownContainer"],
[data-testid="stAlert"] p {
  color: var(--rs-text);
}
[data-testid="stDialog"],
[role="dialog"] > div {
  background: var(--rs-card);
  border-color: var(--rs-border);
  color: var(--rs-text);
}
pre,
[data-testid="stCode"] {
  background: var(--rs-subtle);
  border: 1px solid var(--rs-border);
  color: var(--rs-text);
}
pre code,
[data-testid="stCode"] code {
  background: var(--rs-subtle);
  color: var(--rs-text);
}
[data-testid="stButton"] button:disabled {
  background: var(--rs-subtle) !important;
  border-color: var(--rs-border) !important;
  color: var(--rs-muted) !important;
  opacity: .68;
}
[data-testid="stPopover"] button,
[data-baseweb="popover"],
[data-baseweb="menu"],
[data-baseweb="select"] [role="listbox"] {
  background: var(--rs-card);
  border-color: var(--rs-border);
  color: var(--rs-text);
}
[data-baseweb="popover"] [role="option"],
[data-baseweb="menu"] [role="option"] {
  color: var(--rs-text);
}
[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] p {
  color: var(--rs-muted);
}
hr, [data-testid="stDivider"] {
  border-color: var(--rs-border);
}
[data-testid="stVerticalBlockBorderWrapper"] {
  background: var(--rs-card);
  border-color: var(--rs-border);
}
[data-testid="stTextInput"] input::placeholder,
[data-testid="stTextArea"] textarea::placeholder {
  color: var(--rs-muted);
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
  background-color: var(--rs-ai-bg);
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
  color: var(--rs-positive-text);
  background: var(--rs-positive-bg);
  border: 1px solid var(--rs-positive-border);
}
.rs-badge-negative, .badge-neg, .badge-ban, .trend-dn {
  color: var(--rs-negative-text);
  background: var(--rs-negative-bg);
  border: 1px solid var(--rs-negative-border);
}
.rs-badge-neutral, .badge-neu, .trend-st {
  color: var(--rs-neutral-text);
  background: var(--rs-neutral-bg);
  border: 1px solid var(--rs-neutral-border);
}
.badge-hot, .badge-low {
  color: var(--rs-neutral-text);
  background: var(--rs-neutral-bg);
  border: 1px solid var(--rs-neutral-border);
}
.st-key-rs_page_header {
  border-bottom: 1px solid var(--rs-border);
  margin-bottom: 1.4rem;
  padding-bottom: .9rem;
}
.st-key-rs_page_header > [data-testid="stVerticalBlock"] {
  gap: 0;
}
.st-key-rs_page_header [data-testid="stHorizontalBlock"] {
  align-items: center;
}
.page-header {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 0;
  margin: 0;
  border: 0;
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
  padding: .45rem .7rem;
  border: 1px solid var(--rs-border);
  border-radius: 9px;
  color: var(--rs-muted);
  background: var(--rs-card);
  max-width: 100%;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
[data-testid="stSegmentedControl"] {
  background: var(--rs-card);
  border: 1px solid var(--rs-border);
  border-radius: 10px;
  padding: 3px;
}
[data-testid="stSegmentedControl"] button {
  color: var(--rs-muted);
  border-radius: 7px;
}
[data-testid="stSegmentedControl"] button[aria-checked="true"],
[data-testid="stSegmentedControl"] button[aria-pressed="true"] {
  background: var(--rs-indigo) !important;
  color: var(--rs-background) !important;
}
.rs-auth-brand {
  background: var(--rs-auth-gradient);
  border: 1px solid var(--rs-auth-border);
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
  border-bottom: 1px solid color-mix(in srgb, var(--rs-sidebar-muted) 24%, var(--rs-sidebar));
  margin-bottom: .8rem;
}
.rs-sidebar-brand strong { display: block; color: var(--rs-sidebar-muted); font-size: 1.1rem; }
.rs-sidebar-brand span { color: var(--rs-sidebar-muted); font-size: .78rem; }
.rs-nav-heading {
  color: var(--rs-sidebar-muted);
  font-size: .67rem;
  font-weight: 700;
  letter-spacing: .12em;
  margin: .8rem .25rem .25rem;
}
.rs-user-block {
  background: var(--rs-sidebar-secondary);
  border: 1px solid color-mix(in srgb, var(--rs-sidebar-muted) 24%, var(--rs-sidebar-secondary));
  border-radius: 10px;
  color: var(--rs-sidebar-muted);
  margin: 1rem 0 .45rem;
  padding: .7rem .8rem;
}
.rs-user-block small { color: var(--rs-sidebar-muted); }
.rs-assistant-brand {
  background: var(--rs-card);
  color: var(--rs-text);
}
.st-key-rs_assistant_backdrop {
  position: fixed !important;
  inset: 0 !important;
  z-index: 10002 !important;
  width: 100vw !important;
  height: 100vh !important;
}
.st-key-rs_assistant_backdrop [data-testid="stButton"],
.st-key-rs_assistant_backdrop button {
  position: fixed !important;
  inset: 0 !important;
  width: 100vw !important;
  height: 100vh !important;
  min-height: 100vh !important;
  padding: 0 !important;
  border: 0 !important;
  border-radius: 0 !important;
  background: color-mix(in srgb, var(--rs-sidebar) 68%, var(--rs-background)) !important;
  color: var(--rs-sidebar-muted) !important;
  font-size: 0 !important;
  opacity: .56;
  cursor: default;
}
.st-key-rs_drawer_header {
  flex: 0 0 auto;
  position: relative;
  z-index: 10006;
  overflow: visible;
  padding: 12px 12px 0;
  border-bottom: 1px solid var(--rs-border);
  background: var(--rs-card);
  background: color-mix(in srgb, var(--rs-card) 98%, var(--rs-background));
  -webkit-backdrop-filter: blur(16px);
  backdrop-filter: blur(16px);
}
.st-key-rs_drawer_header [data-testid="stVerticalBlock"] {
  gap: 0;
}
.st-key-rs_drawer_header [data-testid="stHorizontalBlock"] {
  align-items: flex-start;
  gap: .5rem;
}
.st-key-rs_drawer_header .rs-assistant-title strong {
  color: var(--rs-text);
}
.st-key-rs_drawer_header .rs-assistant-title small {
  color: var(--rs-muted);
}
.st-key-rs_drawer_header .rs-assistant-avatar {
  color: var(--rs-text);
  background: var(--rs-subtle);
  background: color-mix(in srgb, var(--rs-subtle) 96%, var(--rs-background));
  border: 1px solid var(--rs-border);
}
.st-key-rs_drawer_header .rs-assistant-divider {
  background: var(--rs-border);
}
.st-key-rs_assistant_launcher {
  position: fixed !important;
  right: 24px !important;
  bottom: 24px !important;
  z-index: 10003 !important;
  width: 56px !important;
  height: 56px !important;
}
.st-key-rs_assistant_launcher [data-testid="stButton"] {
  width: 56px !important;
}
.st-key-rs_assistant_launcher [data-testid="stButton"] button {
  width: 56px !important;
  height: 56px !important;
  min-height: 56px !important;
  padding: 0 !important;
  border: 1px solid var(--rs-border) !important;
  border-radius: 50% !important;
  background: var(--rs-card) !important;
  background: color-mix(in srgb, var(--rs-card) 96%, var(--rs-background)) !important;
  color: var(--rs-text) !important;
  box-shadow: var(--rs-shadow);
  -webkit-backdrop-filter: blur(14px);
  backdrop-filter: blur(14px);
  font-size: 1.55rem !important;
  font-weight: 800;
  animation: rs-launcher-pulse 2.4s ease-in-out infinite;
}
.st-key-rs_assistant_launcher [data-testid="stButton"] button:hover {
  background: var(--rs-subtle) !important;
  background: color-mix(in srgb, var(--rs-subtle) 96%, var(--rs-background)) !important;
  border-color: var(--rs-indigo) !important;
  transform: translateY(-3px);
  box-shadow: var(--rs-shadow-strong);
}
.st-key-rs_drawer {
  box-sizing: border-box !important;
  position: fixed !important;
  top: 0 !important;
  right: 0 !important;
  bottom: 0 !important;
  left: auto !important;
  width: min(420px, 92vw) !important;
  max-width: 92vw !important;
  height: 100vh !important;
  height: 100dvh !important;
  max-height: 100vh !important;
  max-height: 100dvh !important;
  z-index: 10005 !important;
  overflow: hidden !important;
  padding: 0 !important;
  background: var(--rs-card) !important;
  background: color-mix(in srgb, var(--rs-card) 98%, var(--rs-background)) !important;
  border: 0 !important;
  border-left: 1px solid var(--rs-border) !important;
  border-radius: 0 !important;
  box-shadow: var(--rs-shadow-strong) !important;
  -webkit-backdrop-filter: blur(20px);
  backdrop-filter: blur(20px);
  animation: rs-drawer-in .18s ease-out both;
  display: flex !important;
  flex-direction: column !important;
}
.rs-drawer-backdrop {
  display: block;
  position: fixed;
  inset: 0;
  z-index: 10002;
  background: color-mix(in srgb, var(--rs-sidebar) 68%, var(--rs-background));
  pointer-events: auto;
}
.st-key-rs_drawer [data-testid="stVerticalBlock"] {
  display: flex;
  flex-direction: column;
  height: 100%;
  min-height: 0;
}
.st-key-rs_drawer_messages {
  flex: 1 1 auto;
  min-height: 0;
  max-height: calc(100vh - 190px);
  overflow-y: auto;
  overscroll-behavior: contain;
  scrollbar-gutter: stable;
  padding: 14px 18px 8px;
}
.st-key-rs_assistant_form {
  flex: 0 0 auto;
  padding: 10px 18px 18px;
  border-top: 1px solid var(--rs-border);
  background: var(--rs-card);
  background: color-mix(in srgb, var(--rs-card) 98%, var(--rs-background));
  -webkit-backdrop-filter: blur(16px);
  backdrop-filter: blur(16px);
}
.st-key-rs_asst_voice_component {
  flex: 0 0 auto;
  min-height: 42px;
  padding: 4px 18px 0;
}
.rs-asst-voice-controls {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: .5rem;
  min-height: 36px;
}
.rs-asst-voice-button {
  min-height: 2rem;
  padding: .3rem .75rem;
  border: 1px solid var(--rs-border);
  border-radius: 999px;
  color: var(--rs-text);
  background: var(--rs-card);
  font: inherit;
  font-size: .76rem;
  cursor: pointer;
}
.rs-asst-voice-button:hover {
  border-color: var(--rs-indigo);
  background: var(--rs-subtle);
}
.rs-asst-voice-button:focus-visible {
  outline: 2px solid var(--rs-focus-ring);
  outline-offset: 2px;
}
.rs-asst-voice-button[hidden] {
  display: none !important;
}
.rs-asst-voice-status {
  color: var(--rs-muted);
  font-size: .72rem;
  line-height: 1.35;
}
.st-key-rs_assistant_form [data-testid="stVerticalBlock"] {
  flex-direction: column;
  align-items: stretch;
  gap: 0;
}
.rs-assistant-heading {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
}
.rs-assistant-avatar {
  width: 38px;
  height: 38px;
  flex: 0 0 38px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border-radius: 12px;
  background: var(--rs-subtle);
  color: var(--rs-text);
  font-size: 1.1rem;
  font-weight: 800;
}
.rs-assistant-title {
  display: flex;
  flex-direction: column;
  flex: 1 1 auto;
  min-width: 0;
}
.rs-assistant-title strong {
  color: var(--rs-text);
  font-size: .92rem;
  line-height: 1.2;
}
.rs-assistant-title small {
  color: var(--rs-muted);
  font-size: .72rem;
  line-height: 1.35;
  display: block;
  max-width: 100%;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.rs-assistant-status { color: var(--rs-text) !important; font-weight: 700; }
.rs-assistant-note { color: var(--rs-muted) !important; }
.st-key-rs_assistant_expand,
.st-key-rs_assistant_close,
.st-key-rs_assistant_close_text {
  position: relative;
  z-index: 1;
}
.rs-assistant-divider {
  height: 1px;
  flex: 0 0 1px;
  margin: 14px 0 0;
  background: var(--rs-border);
}
.rs-chat-row {
  display: flex;
  width: 100%;
  margin: 0 0 10px;
}
.rs-chat-user { justify-content: flex-end; }
.rs-chat-assistant { justify-content: flex-start; }
.rs-chat-bubble {
  max-width: 88%;
  padding: 9px 12px;
  border-radius: 14px;
  color: var(--rs-text);
  line-height: 1.45;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}
.rs-chat-user-bubble {
  background: var(--rs-assistant-user-bg);
  background: color-mix(in srgb, var(--rs-assistant-user-bg) 96%, var(--rs-background));
  border: 1px solid var(--rs-border);
  -webkit-backdrop-filter: blur(8px);
  backdrop-filter: blur(8px);
}
.rs-chat-assistant-bubble {
  background: var(--rs-assistant-assistant-bg);
  background: color-mix(in srgb, var(--rs-assistant-assistant-bg) 96%, var(--rs-background));
  border: 1px solid var(--rs-border);
  -webkit-backdrop-filter: blur(8px);
  backdrop-filter: blur(8px);
}
.rs-chat-error {
  background: var(--rs-assistant-error-bg);
  background: color-mix(in srgb, var(--rs-assistant-error-bg) 96%, var(--rs-background));
  border-color: var(--rs-negative-border);
  color: var(--rs-text);
}
.st-key-rs_drawer_messages .st-key-rs_assistant_new_chat button {
  min-height: 1.7rem;
  padding: .1rem .25rem;
  color: var(--rs-muted) !important;
  background: var(--rs-card) !important;
  border: 0 !important;
  font-size: .72rem;
  text-decoration: underline;
}
.st-key-rs_assistant_suggestions [data-testid="stVerticalBlock"] {
  flex-direction: row;
  flex-wrap: wrap;
  align-items: flex-start;
  gap: .5rem;
}
.st-key-rs_assistant_suggestions [class*="st-key-rs_assistant_suggestion_"] {
  flex: 0 1 auto !important;
  width: fit-content !important;
  max-width: 100%;
}
.st-key-rs_assistant_suggestions [class*="st-key-rs_assistant_suggestion_"] [data-testid="stButton"] {
  width: fit-content !important;
  max-width: 100%;
}
.st-key-rs_assistant_suggestions [class*="st-key-rs_assistant_suggestion_"] button {
  width: auto !important;
  max-width: 100%;
  min-height: 2rem;
  padding: .35rem .7rem;
  border-radius: 999px;
  color: var(--rs-text) !important;
  background: var(--rs-assistant-user-bg);
  background: color-mix(in srgb, var(--rs-assistant-user-bg) 96%, var(--rs-background));
  border: 1px solid var(--rs-border) !important;
  font-size: .76rem;
  white-space: normal;
  text-align: left;
  -webkit-backdrop-filter: blur(8px);
  backdrop-filter: blur(8px);
  transition: background-color .16s ease, border-color .16s ease, transform .16s ease, box-shadow .16s ease;
}
.st-key-rs_assistant_suggestions [class*="st-key-rs_assistant_suggestion_"] button:hover {
  background: var(--rs-subtle) !important;
  background: color-mix(in srgb, var(--rs-subtle) 96%, var(--rs-background)) !important;
  border-color: var(--rs-indigo) !important;
  box-shadow: var(--rs-shadow);
  transform: translateY(-1px);
}
.st-key-rs_assistant_suggestions [class*="st-key-rs_assistant_suggestion_"] button:focus-visible {
  outline: 2px solid var(--rs-focus-ring) !important;
  outline-offset: 2px;
}
.st-key-rs_assistant_expand button,
.st-key-rs_assistant_close button {
  box-sizing: border-box;
  width: 36px !important;
  min-width: 36px !important;
  height: 36px !important;
  min-height: 36px !important;
  padding: 0 !important;
  border: 1px solid var(--rs-border) !important;
  border-radius: 50% !important;
  background: var(--rs-card) !important;
  background: color-mix(in srgb, var(--rs-card) 96%, var(--rs-background)) !important;
  color: var(--rs-text) !important;
  font-size: 1.1rem;
}
.st-key-rs_assistant_close_text button {
  width: 100% !important;
  min-width: 48px !important;
  min-height: 36px !important;
  padding: 0 4px !important;
  border: 0 !important;
  background: var(--rs-card) !important;
  color: var(--rs-muted) !important;
  font-size: .7rem !important;
}
.st-key-rs_drawer_header .st-key-rs_assistant_expand button:hover,
.st-key-rs_drawer_header .st-key-rs_assistant_close button:hover,
.st-key-rs_drawer_header .st-key-rs_assistant_close_text button:hover {
  background: var(--rs-subtle) !important;
  color: var(--rs-text) !important;
  border-color: var(--rs-indigo) !important;
}
.st-key-rs_assistant_send button {
  min-height: 2.7rem;
  border-radius: 999px;
  background: var(--rs-subtle) !important;
  color: var(--rs-text) !important;
  border: 1px solid var(--rs-border) !important;
}
.st-key-rs_drawer [data-testid="stTextInput"] input {
  min-height: 2.7rem;
  border-radius: 999px;
  padding-left: 14px;
  color: var(--rs-text);
  background: var(--rs-card);
  background: color-mix(in srgb, var(--rs-card) 98%, var(--rs-background));
  border-color: var(--rs-border);
  -webkit-backdrop-filter: blur(12px);
  backdrop-filter: blur(12px);
}
@keyframes rs-drawer-in {
  from { opacity: .8; transform: translateX(28px); }
  to { opacity: 1; transform: translateX(0); }
}
@keyframes rs-launcher-pulse {
  0%, 100% { box-shadow: var(--rs-shadow); }
  50% { box-shadow: var(--rs-shadow-strong); }
}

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
.brow-active { background: var(--rs-positive-bg) !important; }
.ban-card { background-color: var(--rs-negative-bg); border-color: var(--rs-negative-border); }
.safe-card { background-color: var(--rs-positive-bg); border-color: var(--rs-positive-border); }
.astep { background: var(--rs-ai-bg); border: 1px solid var(--rs-border); }
.astep-n { background-color: var(--rs-indigo); }
.dz-orange { background: var(--rs-neutral-bg); border-color: var(--rs-neutral-border); }
.dz-red { background: var(--rs-negative-bg); border-color: var(--rs-negative-border); }
.chip { background: var(--rs-subtle); border: 1px solid var(--rs-border); color: var(--rs-indigo); }
.glow-purple { color: var(--rs-violet); text-shadow: none; }
.glow-cyan { color: var(--rs-teal); text-shadow: none; }
.glow-green { color: var(--rs-positive); text-shadow: none; }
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
  .st-key-rs_assistant_launcher [data-testid="stButton"] button,
  .st-key-rs_drawer,
  .st-key-rs_assistant_suggestions [class*="st-key-rs_assistant_suggestion_"] button,
  .st-key-rs_assistant_launcher [data-testid="stButton"] button:hover,
  .st-key-rs_assistant_suggestions [class*="st-key-rs_assistant_suggestion_"] button:hover {
    animation: none !important;
    transition: none !important;
    transform: none !important;
  }
}
@media (max-width: 760px) {
  .main .block-container { padding: 1.1rem 1rem 2rem; }
  .rs-page-batch { margin: .5rem 0 0; }
}
@media (max-width: 768px) {
  .st-key-rs_drawer {
    top: 0 !important;
    right: 0 !important;
    bottom: 0 !important;
    left: auto !important;
    width: min(420px, 92vw) !important;
    max-width: 92vw !important;
    height: 100vh !important;
    height: 100dvh !important;
    max-height: 100vh !important;
    max-height: 100dvh !important;
    border-left: 1px solid var(--rs-border) !important;
    box-shadow: var(--rs-shadow-strong) !important;
  }
  .st-key-rs_drawer_messages {
    max-height: calc(100vh - 190px);
    max-height: calc(100dvh - 190px);
  }
}
"""


def apply_styles(theme):
    resolved_theme = resolve_theme(theme, st.context.cookies)
    tokens = THEME_TOKENS[resolved_theme]
    css = _CSS_TEMPLATE
    for token, value in tokens.items():
        css = css.replace(f"__{token.upper()}__", value)
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
