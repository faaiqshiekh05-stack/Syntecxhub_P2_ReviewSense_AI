import requests
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import time
from datetime import datetime
from langdetect import detect
from deep_translator import GoogleTranslator

st.set_page_config(page_title="ReviewSense AI", page_icon="🧠", layout="wide", initial_sidebar_state="expanded")

API_URL = "http://127.0.0.1:8000"
CATEGORIES = ["General","Electronic Devices","Electronic Accessories","TV & Home Appliances",
    "Groceries & Pets","Health & Beauty","Men's Fashion","Women's Fashion","Mother & Baby",
    "Home & Lifestyle","Sports & Outdoor","Watches, Bags & Jewellery","Automotive & Motorbike"]

for k,v in {'enable_translation':True,'ban_threshold':-30,'logged_in':False,'user_name':"",
    'user_id':None,'access_token':None,'chat_messages':[],'selected_batch_id':None,'selected_batch_name':"All Data",
    'active_menu':"Dashboard"}.items():
    if k not in st.session_state: st.session_state[k]=v

# ═══════════════════════════════════════════════════════════
#  GLOBAL CSS — Cyber Violet × Electric Cyan × Deep Space
# ═══════════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;600&display=swap');

/* ── RESET ── */
*, *::before, *::after { box-sizing: border-box; }
html, body, [class*="css"], .stApp {
    font-family: 'Inter', sans-serif !important;
    background: #050508 !important;
    color: #cbd5e1 !important;
}
.main, .main .block-container {
    background: #050508 !important;
    padding: 1.6rem 2.2rem !important;
    max-width: 1280px !important;
}

/* ── SIDEBAR ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #08080f 0%, #0c0c18 40%, #08080f 100%) !important;
    border-right: 1px solid rgba(124,58,237,0.2) !important;
    width: 240px !important;
}
[data-testid="stSidebar"] > div:first-child { padding: 0 !important; }

/* ── NAV RADIO ── */
[data-testid="stSidebar"] .stRadio > div { gap: 1px !important; padding: 0 !important; }
[data-testid="stSidebar"] .stRadio label {
    background: transparent !important;
    border: none !important;
    border-radius: 0 !important;
    padding: 10px 20px !important;
    font-size: 0.83rem !important;
    color: #64748b !important;
    transition: all 0.18s ease !important;
    cursor: pointer !important;
    display: flex !important;
    align-items: center !important;
    width: 100% !important;
    margin: 0 !important;
    border-left: 3px solid transparent !important;
}
[data-testid="stSidebar"] .stRadio label:hover {
    background: rgba(124,58,237,0.08) !important;
    color: #a78bfa !important;
    border-left-color: rgba(124,58,237,0.4) !important;
}
[data-testid="stSidebar"] .stRadio label[data-baseweb] { padding: 10px 20px !important; }
[data-testid="stSidebar"] .stSelectbox > div > div {
    background: rgba(124,58,237,0.08) !important;
    border: 1px solid rgba(124,58,237,0.25) !important;
    border-radius: 8px !important;
    color: #c4b5fd !important;
    font-size: 0.83rem !important;
}
[data-testid="stSidebar"] .stSelectbox label { color: #475569 !important; font-size: 0.75rem !important; }

/* ── HEADINGS ── */
h1,h2,h3,h4,h5,h6 { color: #f1f5f9 !important; font-family: 'Inter', sans-serif !important; }
p, li, span, div { font-family: 'Inter', sans-serif !important; }
label { color: #94a3b8 !important; font-size: 0.83rem !important; font-weight: 500 !important; }

/* ── METRICS ── */
[data-testid="metric-container"] {
    background: linear-gradient(135deg, #0c0c1a 0%, #111128 100%) !important;
    border: 1px solid rgba(124,58,237,0.2) !important;
    border-top: 2px solid !important;
    border-radius: 14px !important;
    padding: 1.3rem 1.5rem !important;
    transition: all 0.25s ease !important;
    position: relative !important;
    overflow: hidden !important;
}
[data-testid="metric-container"]::before {
    content: '';
    position: absolute; top: 0; left: 0; right: 0; height: 2px;
    background: linear-gradient(90deg, #7c3aed, #06b6d4);
}
[data-testid="metric-container"]:hover {
    border-color: rgba(124,58,237,0.45) !important;
    transform: translateY(-3px) !important;
    box-shadow: 0 12px 40px rgba(124,58,237,0.18) !important;
}
[data-testid="stMetricValue"] {
    font-size: 2rem !important; font-weight: 800 !important;
    background: linear-gradient(135deg,#a78bfa,#22d3ee) !important;
    -webkit-background-clip: text !important; -webkit-text-fill-color: transparent !important;
}
[data-testid="stMetricLabel"] { color: #475569 !important; font-size: 0.78rem !important; text-transform: uppercase !important; letter-spacing: 0.8px !important; }

/* ── BUTTONS ── */
.stButton > button {
    background: linear-gradient(135deg, #7c3aed 0%, #2563eb 100%) !important;
    color: white !important; border: none !important;
    border-radius: 8px !important; font-weight: 600 !important;
    font-size: 0.85rem !important; padding: 0.52rem 1.5rem !important;
    transition: all 0.22s ease !important;
    box-shadow: 0 4px 16px rgba(124,58,237,0.35) !important;
    letter-spacing: 0.2px !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 28px rgba(124,58,237,0.55) !important;
    background: linear-gradient(135deg, #8b5cf6 0%, #3b82f6 100%) !important;
}

/* ── INPUTS ── */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stSelectbox > div > div,
.stNumberInput > div > div > input {
    background: #0c0c1a !important;
    border: 1px solid rgba(124,58,237,0.25) !important;
    border-radius: 8px !important;
    color: #e2e8f0 !important;
    font-size: 0.88rem !important;
    font-family: 'Inter', sans-serif !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: #7c3aed !important;
    box-shadow: 0 0 0 3px rgba(124,58,237,0.15) !important;
    outline: none !important;
}
.stTextInput label,.stTextArea label,.stSelectbox label,.stNumberInput label {
    color: #64748b !important; font-size: 0.8rem !important; font-weight: 500 !important;
}

/* ── TABS ── */
.stTabs [data-baseweb="tab-list"] {
    background: rgba(124,58,237,0.06) !important;
    border: 1px solid rgba(124,58,237,0.15) !important;
    border-radius: 10px !important; padding: 4px !important; gap: 3px !important;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 7px !important; color: #64748b !important;
    font-weight: 500 !important; font-size: 0.85rem !important;
    padding: 7px 16px !important;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg,#7c3aed,#2563eb) !important;
    color: white !important; box-shadow: 0 4px 12px rgba(124,58,237,0.35) !important;
}

/* ── ALERTS ── */
[data-testid="stAlert"] { border-radius: 10px !important; }
.stInfo > div { background: rgba(6,182,212,0.08) !important; border: 1px solid rgba(6,182,212,0.25) !important; border-radius: 10px !important; color: #67e8f9 !important; }
.stWarning > div { background: rgba(245,158,11,0.08) !important; border: 1px solid rgba(245,158,11,0.25) !important; border-radius: 10px !important; color: #fcd34d !important; }
.stSuccess > div { background: rgba(16,185,129,0.08) !important; border: 1px solid rgba(16,185,129,0.25) !important; border-radius: 10px !important; color: #6ee7b7 !important; }
.stError > div { background: rgba(239,68,68,0.08) !important; border: 1px solid rgba(239,68,68,0.25) !important; border-radius: 10px !important; color: #fca5a5 !important; }

/* ── SPINNER ── */
.stSpinner > div { border-top-color: #7c3aed !important; }

/* ── FILE UPLOADER ── */
[data-testid="stFileUploader"] > div {
    background: rgba(124,58,237,0.04) !important;
    border: 2px dashed rgba(124,58,237,0.3) !important;
    border-radius: 12px !important;
    transition: border-color 0.2s !important;
}
[data-testid="stFileUploader"] > div:hover { border-color: rgba(124,58,237,0.6) !important; }

/* ── DATAFRAME ── */
[data-testid="stDataFrame"] {
    border: 1px solid rgba(124,58,237,0.18) !important;
    border-radius: 12px !important; overflow: hidden !important;
}

/* ── SLIDER ── */
.stSlider [data-baseweb="slider"] > div > div { background: rgba(124,58,237,0.3) !important; }
.stSlider [data-baseweb="slider"] [role="slider"] { background: #7c3aed !important; border-color: #a78bfa !important; box-shadow: 0 0 0 4px rgba(124,58,237,0.25) !important; }

/* ── CHECKBOX ── */
.stCheckbox [data-testid="stWidgetLabel"] { color: #94a3b8 !important; }

/* ── DIVIDER ── */
hr { border: none !important; border-top: 1px solid rgba(124,58,237,0.12) !important; margin: 1.8rem 0 !important; }

/* ══════════════════════════════════
   CUSTOM COMPONENTS
══════════════════════════════════ */

/* Page header with glow line */
.page-header {
    display: flex; align-items: center; gap: 14px;
    padding: 16px 22px; margin-bottom: 24px;
    background: linear-gradient(135deg, rgba(124,58,237,0.08), rgba(6,182,212,0.04));
    border: 1px solid rgba(124,58,237,0.18);
    border-left: 3px solid;
    border-image: linear-gradient(180deg,#7c3aed,#06b6d4) 1;
    border-radius: 0 12px 12px 0;
    position: relative; overflow: hidden;
}
.page-header::after {
    content: ''; position: absolute; top: 0; right: 0;
    width: 40%; height: 100%;
    background: linear-gradient(90deg,transparent,rgba(124,58,237,0.03));
}
.page-header-icon { font-size: 1.6rem; }
.page-header-title { font-size: 1.25rem; font-weight: 800; color: #f1f5f9; }
.page-header-sub { font-size: 0.78rem; color: #475569; margin-top: 1px; }

/* KPI Card */
.kpi-row { display: grid; grid-template-columns: repeat(4,1fr); gap: 14px; margin-bottom: 24px; }
.kpi-card {
    background: linear-gradient(135deg,#0c0c1a,#111128);
    border: 1px solid rgba(124,58,237,0.18);
    border-radius: 14px; padding: 18px 20px;
    position: relative; overflow: hidden;
    transition: all 0.25s;
}
.kpi-card::before {
    content:''; position:absolute; top:0; left:0; right:0; height:2px;
    background: var(--accent, linear-gradient(90deg,#7c3aed,#06b6d4));
}
.kpi-card:hover { transform:translateY(-3px); border-color:rgba(124,58,237,0.4); box-shadow:0 12px 36px rgba(124,58,237,0.15); }
.kpi-icon { font-size:1.3rem; margin-bottom:8px; }
.kpi-val { font-size:1.9rem; font-weight:800; background:linear-gradient(135deg,#a78bfa,#22d3ee); -webkit-background-clip:text; -webkit-text-fill-color:transparent; line-height:1; }
.kpi-label { font-size:0.72rem; color:#475569; text-transform:uppercase; letter-spacing:0.8px; margin-top:4px; }
.kpi-delta { font-size:0.75rem; margin-top:6px; }

/* Glass panel */
.panel {
    background: linear-gradient(135deg,rgba(12,12,26,0.98),rgba(17,17,40,0.98));
    border: 1px solid rgba(124,58,237,0.18);
    border-radius: 16px; padding: 22px 24px; margin-bottom: 16px;
    transition: border-color 0.2s, box-shadow 0.2s;
}
.panel:hover { border-color: rgba(124,58,237,0.35); box-shadow: 0 8px 32px rgba(0,0,0,0.4); }
.panel-title { font-size:0.7rem; font-weight:700; color:#475569; text-transform:uppercase; letter-spacing:1.2px; margin-bottom:14px; }

/* Product card — full featured */
.prod-card {
    background: linear-gradient(145deg,#0c0c1a,#0f0f22);
    border: 1px solid rgba(124,58,237,0.2);
    border-radius: 18px; padding: 22px 22px 18px;
    margin-bottom: 14px; position: relative; overflow: hidden;
    transition: all 0.28s cubic-bezier(.4,0,.2,1);
}
.prod-card::before {
    content:''; position:absolute; top:0; left:0; right:0; height:2px;
    background: linear-gradient(90deg,#7c3aed,#06b6d4,#10b981);
}
.prod-card:hover { transform:translateY(-4px); border-color:rgba(124,58,237,0.5); box-shadow:0 20px 48px rgba(0,0,0,0.5),0 0 0 1px rgba(124,58,237,0.15); }
.prod-score-ring {
    width:56px; height:56px; border-radius:50%;
    display:flex; align-items:center; justify-content:center;
    font-size:1rem; font-weight:900;
    background: conic-gradient(#7c3aed var(--pct,70%), rgba(124,58,237,0.1) 0);
    box-shadow: 0 0 20px rgba(124,58,237,0.25);
}

/* Sentiment bar */
.sbar-wrap { height:8px; border-radius:50px; overflow:hidden; display:flex; gap:2px; margin:8px 0 4px; }
.sbar-pos { background:linear-gradient(90deg,#10b981,#059669); box-shadow:0 0 8px rgba(16,185,129,0.4); }
.sbar-neu { background:#4f46e5; }
.sbar-neg { background:linear-gradient(90deg,#ef4444,#dc2626); box-shadow:0 0 8px rgba(239,68,68,0.35); }

/* Trend pill */
.trend-up   { color:#10b981; background:rgba(16,185,129,0.1); border:1px solid rgba(16,185,129,0.25); padding:3px 10px; border-radius:50px; font-size:0.75rem; font-weight:600; }
.trend-dn   { color:#ef4444; background:rgba(239,68,68,0.1); border:1px solid rgba(239,68,68,0.25); padding:3px 10px; border-radius:50px; font-size:0.75rem; font-weight:600; }
.trend-st   { color:#6366f1; background:rgba(99,102,241,0.1); border:1px solid rgba(99,102,241,0.25); padding:3px 10px; border-radius:50px; font-size:0.75rem; font-weight:600; }

/* Badge */
.badge { display:inline-block; padding:3px 12px; border-radius:50px; font-weight:700; font-size:0.72rem; letter-spacing:0.4px; text-transform:uppercase; }
.badge-pos { background:rgba(16,185,129,0.12); border:1px solid rgba(16,185,129,0.35); color:#34d399; }
.badge-neu { background:rgba(99,102,241,0.12); border:1px solid rgba(99,102,241,0.35); color:#818cf8; }
.badge-neg { background:rgba(239,68,68,0.12); border:1px solid rgba(239,68,68,0.35); color:#f87171; }
.badge-hot { background:rgba(245,158,11,0.12); border:1px solid rgba(245,158,11,0.35); color:#fbbf24; }
.badge-low { background:rgba(249,115,22,0.12); border:1px solid rgba(249,115,22,0.35); color:#fb923c; }
.badge-ban { background:rgba(239,68,68,0.08); border:1px solid #ef4444; color:#ef4444; }

/* Stat chip */
.chip { display:inline-flex; align-items:center; gap:5px; background:rgba(124,58,237,0.1); border:1px solid rgba(124,58,237,0.2); border-radius:50px; padding:3px 10px; font-size:0.76rem; color:#c4b5fd; font-weight:500; }

/* Section divider */
.sdiv { display:flex; align-items:center; gap:12px; margin:20px 0 16px; }
.sdiv-line { flex:1; height:1px; background:linear-gradient(90deg,rgba(124,58,237,0.3),transparent); }
.sdiv-label { font-size:0.72rem; font-weight:700; color:#7c3aed; text-transform:uppercase; letter-spacing:1px; white-space:nowrap; }

/* Batch row */
.brow {
    background:linear-gradient(135deg,#08080f,#0c0c18);
    border:1px solid rgba(124,58,237,0.15);
    border-left:3px solid #4f46e5;
    border-radius:12px; padding:16px 18px; margin-bottom:10px;
    transition:all 0.2s;
}
.brow:hover { border-color:rgba(124,58,237,0.35); border-left-color:#7c3aed; }
.brow-active { border-left-color:#10b981 !important; border-color:rgba(16,185,129,0.25) !important; background:linear-gradient(135deg,#030f09,#051208) !important; }

/* Result card (sentiment output) */
.result-card {
    border-radius: 20px; padding: 36px 28px; text-align: center;
    margin: 18px 0; position: relative; overflow: hidden;
}
.result-card::before {
    content:''; position:absolute; inset:0;
    border-radius:20px;
    padding:1.5px;
    -webkit-mask:linear-gradient(#fff 0 0) content-box,linear-gradient(#fff 0 0);
    -webkit-mask-composite:xor;
    mask-composite:exclude;
}

/* Analysis step */
.astep {
    display:flex; gap:14px; align-items:flex-start;
    background:rgba(124,58,237,0.05); border:1px solid rgba(124,58,237,0.1);
    border-radius:10px; padding:11px 15px; margin-bottom:7px;
}
.astep-n {
    min-width:26px; height:26px; border-radius:50%;
    background:linear-gradient(135deg,#7c3aed,#2563eb);
    display:flex; align-items:center; justify-content:center;
    font-size:0.75rem; font-weight:700; color:white; flex-shrink:0;
}

/* Ban card */
.ban-card {
    background:linear-gradient(135deg,#12020a,#1e0509);
    border:1px solid rgba(239,68,68,0.35);
    border-radius:14px; padding:20px 22px; margin-bottom:12px;
    position:relative; overflow:hidden;
    transition: box-shadow 0.2s;
}
.ban-card::before { content:''; position:absolute; top:0; left:0; right:0; height:2px; background:linear-gradient(90deg,#ef4444,#f97316); }
.ban-card:hover { box-shadow:0 8px 32px rgba(239,68,68,0.15); }

/* Safe card */
.safe-card {
    background:linear-gradient(135deg,#020f08,#030f0a);
    border:1px solid rgba(16,185,129,0.3);
    border-radius:14px; padding:20px 22px; margin-bottom:12px;
    position:relative; overflow:hidden;
    transition: box-shadow 0.2s;
}
.safe-card::before { content:''; position:absolute; top:0; left:0; right:0; height:2px; background:linear-gradient(90deg,#10b981,#06b6d4); }
.safe-card:hover { box-shadow:0 8px 32px rgba(16,185,129,0.12); }

/* Aspect progress */
.aspect-row {
    background:linear-gradient(135deg,#0c0c1a,#0f0f22);
    border:1px solid rgba(124,58,237,0.14);
    border-radius:12px; padding:14px 18px; margin-bottom:8px;
    transition:border-color 0.2s;
}
.aspect-row:hover { border-color:rgba(124,58,237,0.3); }
.aspect-prog { background:rgba(255,255,255,0.05); border-radius:50px; height:7px; overflow:hidden; margin-top:8px; }
.aspect-fill { height:100%; border-radius:50px; transition:width 0.4s ease; }

/* Auth card */
.auth-outer {
    background:linear-gradient(135deg,#08080f,#0c0c18);
    border:1px solid rgba(124,58,237,0.2);
    border-radius:22px; padding:36px 32px;
    box-shadow:0 32px 80px rgba(0,0,0,0.7),0 0 0 1px rgba(124,58,237,0.08);
}

/* Sidebar user pill */
.user-pill {
    background:rgba(124,58,237,0.1); border:1px solid rgba(124,58,237,0.22);
    border-radius:8px; padding:9px 14px; margin:0 12px 6px;
    font-size:0.8rem; color:#a78bfa;
}
.user-pill span { color:#64748b; font-size:0.72rem; display:block; margin-top:1px; }

/* Active filter bar */
.filter-bar {
    background:rgba(16,185,129,0.06); border:1px solid rgba(16,185,129,0.22);
    border-radius:8px; padding:9px 14px; margin:0 12px 8px;
    font-size:0.78rem; color:#34d399;
}

/* Settings panel */
.set-panel {
    background:linear-gradient(135deg,#0c0c1a,#0f0f22);
    border:1px solid rgba(124,58,237,0.18);
    border-radius:14px; padding:22px 24px; margin-bottom:14px;
}
.set-title { font-size:0.7rem; font-weight:700; color:#7c3aed; text-transform:uppercase; letter-spacing:1px; margin-bottom:14px; }

/* Platform pill */
.plat-pill {
    background:rgba(16,185,129,0.06); border:1px solid rgba(16,185,129,0.2);
    border-radius:8px; padding:8px 14px; margin-bottom:7px;
    font-size:0.83rem; color:#34d399; font-weight:500;
}

/* Danger zone */
.dz-orange { background:rgba(249,115,22,0.06); border:1px solid rgba(249,115,22,0.2); border-radius:10px; padding:14px 16px; margin-bottom:10px; }
.dz-red    { background:rgba(239,68,68,0.06);  border:1px solid rgba(239,68,68,0.2);  border-radius:10px; padding:14px 16px; margin-bottom:10px; }

/* Table header */
.tbl-header {
    background:linear-gradient(90deg,rgba(124,58,237,0.12),rgba(6,182,212,0.06));
    border:1px solid rgba(124,58,237,0.18); border-radius:10px;
    padding:10px 18px; margin-bottom:10px;
    font-size:0.75rem; font-weight:700; color:#7c3aed;
    text-transform:uppercase; letter-spacing:0.8px;
}

/* Scraper URL box */
.url-chip {
    background:#0c0c1a; border:1px solid rgba(124,58,237,0.2);
    border-radius:8px; padding:6px 14px; font-family:'JetBrains Mono',monospace;
    font-size:0.78rem; color:#06b6d4;
}

/* Glow text */
.glow-purple { color:#a78bfa; text-shadow:0 0 20px rgba(167,139,250,0.4); }
.glow-cyan   { color:#22d3ee; text-shadow:0 0 20px rgba(34,211,238,0.4); }
.glow-green  { color:#34d399; text-shadow:0 0 20px rgba(52,211,153,0.35); }

/* Number stat */
.big-num {
    font-size:2.6rem; font-weight:900;
    background:linear-gradient(135deg,#a78bfa 0%,#22d3ee 60%,#34d399 100%);
    -webkit-background-clip:text; -webkit-text-fill-color:transparent;
    line-height:1; display:inline-block;
}

/* Horizontal rule with glow */
.glow-hr {
    height:1px; background:linear-gradient(90deg,transparent,#7c3aed,transparent);
    border:none; margin:20px 0;
}

/* ── Hide sidebar keyboard_double arrow text ── */
[data-testid="collapsedControl"] { display:none !important; }
[data-testid="stSidebarCollapsedControl"] { display:none !important; }
button[kind="header"] { display:none !important; }
[data-testid="stSidebar"] [data-testid="stSidebarNav"] { display:none !important; }
section[data-testid="stSidebarContent"] > div:first-child button {
    display:none !important;
}

/* ── Sidebar logo area ── */
.sb-logo {
    text-align:center;
    padding:20px 12px 16px;
    border-bottom:1px solid rgba(124,58,237,0.15);
    margin-bottom:10px;
}
.sb-logo-icon {
    font-size:2.6rem;
    display:block;
    filter:drop-shadow(0 0 18px rgba(124,58,237,0.65));
    margin-bottom:6px;
}
.sb-logo-name {
    font-size:0.95rem; font-weight:800;
    background:linear-gradient(90deg,#a78bfa,#22d3ee);
    -webkit-background-clip:text; -webkit-text-fill-color:transparent;
    display:block; letter-spacing:-0.3px;
}
.sb-logo-sub {
    font-size:0.56rem; color:#334155;
    letter-spacing:2px; text-transform:uppercase;
    display:block; margin-top:3px;
}
</style>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════
#  HELPERS
# ═══════════════════════════════════════════════════════════
CC  = {'Positive':'#10b981','Negative':'#ef4444','Neutral':'#6366f1'}
PLT = dict(paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',
           font=dict(family='Inter',color='#64748b'),margin=dict(t=16,b=16,l=16,r=16))

def spie(df,col='sentiment'):
    fig=px.pie(df,names=col,color=col,color_discrete_map=CC,hole=0.52)
    fig.update_layout(**PLT,showlegend=True,
        legend=dict(orientation='h',yanchor='bottom',y=-0.28,font=dict(color='#64748b',size=11)))
    fig.update_traces(textposition='inside',textinfo='percent+label',
        textfont=dict(size=11,color='white'),
        marker=dict(line=dict(color='#050508',width=3)))
    return fig

def sbar(df,col='sentiment'):
    c=df[col].value_counts().reset_index(); c.columns=[col,'count']
    fig=px.bar(c,x=col,y='count',color=col,color_discrete_map=CC,text='count')
    fig.update_layout(**PLT,showlegend=False,bargap=0.35,
        xaxis=dict(showgrid=False,color='#475569',tickfont=dict(size=11)),
        yaxis=dict(gridcolor='rgba(124,58,237,0.08)',color='#475569',tickfont=dict(size=10)))
    fig.update_traces(textposition='outside',marker_line_width=0,
        textfont=dict(color='#94a3b8',size=11))
    return fig

def area_chart(df,x,y):
    fig=px.area(df,x=x,y=y,markers=True,color_discrete_sequence=['#7c3aed'])
    fig.update_layout(**PLT,
        xaxis=dict(showgrid=False,color='#475569'),
        yaxis=dict(gridcolor='rgba(124,58,237,0.08)',color='#475569'))
    fig.update_traces(fill='tozeroy',fillcolor='rgba(124,58,237,0.1)',
        line=dict(color='#7c3aed',width=2.5),
        marker=dict(color='#a78bfa',size=5,line=dict(color='#050508',width=2)))
    return fig

def api(endpoint,method='GET',**kw):
    try:
        fn=requests.get if method=='GET' else (requests.post if method=='POST' else requests.delete)
        headers=kw.pop("headers",{})
        if st.session_state.get('access_token'):
            headers={**headers,"Authorization":f"Bearer {st.session_state['access_token']}"}
        r=fn(f"{API_URL}{endpoint}",headers=headers,**kw)
        if r.status_code==401:
            handle_unauthorized()
            return None
        return r.json() if r.status_code==200 else None
    except: return None

def auth_headers():
    token=st.session_state.get('access_token')
    return {"Authorization":f"Bearer {token}"} if token else {}

def handle_unauthorized():
    st.session_state['logged_in']=False
    st.session_state['access_token']=None
    st.session_state['user_name']=""; st.session_state['user_id']=None
    st.session_state['selected_batch_id']=None
    st.session_state['selected_batch_name']="All Data"
    st.session_state['auth_message']="Your session expired or was not authorized. Please sign in again."
    st.rerun()

def get_batch_reviews(bid):
    return api(f"/batches/{bid}/reviews") or []

def get_all_batches():
    return api("/batches") or []

def get_history():
    return api("/history") or []

def get_metrics(bid=None):
    url="/dashboard/metrics"+(f"?batch_id={bid}" if bid else "")
    return api(url) or None

def preprocess(text):
    try:
        lang=detect(text)
        if st.session_state['enable_translation'] and lang!='en':
            text=GoogleTranslator(source='auto',target='en').translate(text)
        return text,lang
    except: return text,'unknown'

def prod_status(score):
    if score>50:    return "🔥 Hot","badge-hot"
    elif score<st.session_state['ban_threshold']: return "🚫 Banned","badge-ban"
    elif score<0:   return "⚠️ Low","badge-low"
    else:           return "📊 Watch","badge-neu"

def trend_cls(t):
    return {"Rising":"trend-up","Falling":"trend-dn","Stable":"trend-st"}.get(t,"trend-st")
def trend_icon(t):
    return {"Rising":"📈 Rising","Falling":"📉 Falling","Stable":"➡️ Stable"}.get(t,"➡️ Stable")

def phdr(icon,title,sub):
    st.markdown(f"""
    <div class="page-header">
        <div class="page-header-icon">{icon}</div>
        <div>
            <div class="page-header-title">{title}</div>
            <div class="page-header-sub">{sub}</div>
        </div>
    </div>""",unsafe_allow_html=True)

def bi_report_markdown(report,ai_report,generated_at,ai_error=None):
    def cell(value):
        return str(value).replace("|","\\|").replace("\r"," ").replace("\n"," ")

    period=report["period"]
    lines=[
        "# Automated Business Intelligence Report",
        "",
        f"Generated: {generated_at}",
        "",
        "## Overview",
        f"- Period: {period['first_review_date'] or 'not enough data'} to {period['last_review_date'] or 'not enough data'}",
        f"- Total reviews: {report['total_reviews']}",
        f"- Total batches: {report['total_batches']}",
        f"- Average rating: {report['average_rating'] if report['average_rating'] is not None else 'not enough data'}",
        f"- Reviews with rating: {report['reviews_with_rating']}",
        "",
        "## Sentiment",
        "| Sentiment | Count | Percent |",
        "|---|---:|---:|",
    ]
    for label,values in report["sentiment_breakdown"].items():
        lines.append(f"| {cell(label.title())} | {values['count']} | {values['percent']}% |")

    lines.extend([
        "",
        "## Products",
        "| Product | Reviews | Positive | Neutral | Negative | Unlabeled | Low sample |",
        "|---|---:|---:|---:|---:|---:|:---:|",
    ])
    for product in report["top_products"]:
        percentages=product["sentiment_percent"]
        lines.append(
            f"| {cell(product['product_name'])} | {product['review_count']} | "
            f"{percentages['positive']}% | {percentages['neutral']}% | "
            f"{percentages['negative']}% | {percentages['unlabeled']}% | "
            f"{'Yes' if product['low_sample'] else 'No'} |"
        )

    lines.extend(["", "## Aspects"])
    if report["aspects"]:
        lines.append("| Aspect | Count |")
        lines.append("|---|---:|")
        for aspect in report["aspects"]:
            lines.append(f"| {cell(aspect['aspect'])} | {aspect['count']} |")
    else:
        lines.append(report["aspect_note"])

    lines.extend(["", "## AI Report"])
    if ai_report:
        lines.append(ai_report)
    elif ai_error:
        lines.append(f"AI report unavailable: {cell(ai_error)}")
    else:
        lines.append("not enough data")
    return "\n".join(lines)+"\n"

def sdiv(label):
    st.markdown(f'<div class="sdiv"><div class="sdiv-line"></div><div class="sdiv-label">{label}</div><div class="sdiv-line" style="background:linear-gradient(90deg,transparent,rgba(124,58,237,0.3));"></div></div>',unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════
#  AUTH
# ═══════════════════════════════════════════════════════════
def show_auth():
    auth_message=st.session_state.pop('auth_message','')
    if auth_message:
        st.warning(auth_message)
    st.markdown("""
    <div style="text-align:center;padding:3rem 0 2rem;">
        <div style="font-size:4rem;margin-bottom:14px;filter:drop-shadow(0 0 30px rgba(124,58,237,0.5));">🧠</div>
        <div style="font-size:3rem;font-weight:900;
                    background:linear-gradient(135deg,#a78bfa 0%,#22d3ee 50%,#34d399 100%);
                    -webkit-background-clip:text;-webkit-text-fill-color:transparent;
                    letter-spacing:-1px;margin-bottom:6px;">ReviewSense AI</div>
        <div style="color:#334155;font-size:0.85rem;letter-spacing:2px;text-transform:uppercase;margin-bottom:28px;">
            Advanced Ecommerce Sentiment Intelligence
        </div>
        <div style="display:flex;justify-content:center;gap:10px;flex-wrap:wrap;">
            <span style="background:rgba(124,58,237,0.1);border:1px solid rgba(124,58,237,0.25);border-radius:50px;padding:5px 16px;font-size:0.79rem;color:#a78bfa;font-weight:500;">⚡ Real-Time NLP</span>
            <span style="background:rgba(6,182,212,0.08);border:1px solid rgba(6,182,212,0.25);border-radius:50px;padding:5px 16px;font-size:0.79rem;color:#22d3ee;font-weight:500;">🌐 50+ Languages</span>
            <span style="background:rgba(16,185,129,0.08);border:1px solid rgba(16,185,129,0.25);border-radius:50px;padding:5px 16px;font-size:0.79rem;color:#34d399;font-weight:500;">📊 Live Intelligence</span>
            <span style="background:rgba(245,158,11,0.08);border:1px solid rgba(245,158,11,0.25);border-radius:50px;padding:5px 16px;font-size:0.79rem;color:#fbbf24;font-weight:500;">🚫 Risk Engine</span>
        </div>
    </div>""",unsafe_allow_html=True)
    _,cc,_=st.columns([1,1.5,1])
    with cc:
        st.markdown('<div class="auth-outer">',unsafe_allow_html=True)
        t1,t2=st.tabs(["🔑  Sign In","✨  Create Account"])
        with t1:
            st.markdown("<div style='height:10px'></div>",unsafe_allow_html=True)
            em=st.text_input("Email",key="le",placeholder="you@example.com")
            pw=st.text_input("Password",type="password",key="lp",placeholder="••••••••")
            st.markdown("<div style='height:4px'></div>",unsafe_allow_html=True)
            if st.button("Sign In →",use_container_width=True,key="lb"):
                if em and pw:
                    try:
                        r=requests.post(f"{API_URL}/login",json={"email":em,"password":pw})
                        if r.status_code==200:
                            d=r.json(); st.session_state.update({
                                'logged_in':True,
                                'user_name':d['name'],
                                'user_id':d['user_id'],
                                'access_token':d['access_token'],
                                'chat_messages':[]
                            })
                            st.success(f"Welcome, {d['name']}! 🎉"); time.sleep(0.6); st.rerun()
                        else: st.error("❌ Invalid credentials.")
                    except Exception as e: st.error(f"Error: {e}")
                else: st.warning("Fill in all fields.")
        with t2:
            st.markdown("<div style='height:10px'></div>",unsafe_allow_html=True)
            rn=st.text_input("Full Name",key="rn"); re=st.text_input("Email",key="re")
            rph=st.text_input("Phone (optional)",key="rph")
            rp=st.text_input("Password",type="password",key="rp")
            rc=st.text_input("Confirm Password",type="password",key="rc")
            if st.button("Create Account →",use_container_width=True,key="rb"):
                if rn and re and rp and rc:
                    if rp!=rc: st.error("Passwords don't match.")
                    else:
                        try:
                            r=requests.post(f"{API_URL}/register",json={"name":rn,"email":re,"password":rp,"contact_number":rph})
                            if r.status_code==200: st.success("✅ Account created! Sign in.")
                            else: st.error(r.json().get("detail","Failed."))
                        except Exception as e: st.error(f"Error: {e}")
                else: st.warning("Fill all required fields.")
        st.markdown('</div>',unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════
#  MAIN APP
# ═══════════════════════════════════════════════════════════
def show_main():
    # ── SIDEBAR ──
    with st.sidebar:
        st.markdown(f"""
        <div class="sb-logo">
            <span class="sb-logo-icon">🧠</span>
            <span class="sb-logo-name">ReviewSense AI</span>
            <span class="sb-logo-sub">Sentiment Intelligence v2</span>
        </div>
        <div class="user-pill">
            👤 {st.session_state['user_name']}
            <span>Logged in</span>
        </div>
        <div style="padding:0 12px;margin-bottom:6px;">
            <div style="font-size:0.65rem;color:#1e293b;text-transform:uppercase;
                        letter-spacing:1.2px;padding:6px 8px 3px;">Navigation</div>
        </div>
        """,unsafe_allow_html=True)

        menu=st.radio("",["🚀  Dashboard","🔎  Single Analysis","📂  Batch Processing",
            "🌐  Web Scraper","📋  Batch History","📊  Aspect Analysis",
            "📈  Product Intelligence","🚫  Ban Products","📜  History","⚙️  Settings",
            "💬  AI Chatbot","🧠  Dataset Intelligence","📊  BI Reports",
            "🗣️  Voice of Customer","🔎  Product Quality Inspector",
            "🧭  Customer Journey","💡  Innovation Suggestions",
            "📉  Model Performance"],
            label_visibility="collapsed")

        st.markdown('<div style="height:1px;background:linear-gradient(90deg,transparent,rgba(124,58,237,0.3),transparent);margin:10px 12px;"></div>',unsafe_allow_html=True)
        st.markdown('<div style="padding:0 12px;"><div style="font-size:0.65rem;color:#1e293b;text-transform:uppercase;letter-spacing:1.2px;padding:3px 8px 3px;">Engine</div></div>',unsafe_allow_html=True)
        model=st.selectbox("",["TextBlob (Fast)","BERT (Deep Learning)","GPT-4 (LLM)"],label_visibility="collapsed")

        if st.session_state['selected_batch_id']:
            st.markdown(f"""
            <div class="filter-bar">
                🔍 <b>Active Filter</b><br>
                <span style="font-size:0.73rem;color:#059669;">{st.session_state['selected_batch_name'][:30]}…</span>
            </div>""",unsafe_allow_html=True)
            if st.button("✕ Clear",use_container_width=True):
                st.session_state['selected_batch_id']=None; st.session_state['selected_batch_name']="All Data"; st.rerun()

        st.markdown('<div style="height:1px;background:linear-gradient(90deg,transparent,rgba(124,58,237,0.3),transparent);margin:10px 12px;"></div>',unsafe_allow_html=True)
        if st.button("🚪 Sign Out",use_container_width=True):
            for k in ['logged_in','user_name','user_id','access_token','selected_batch_id']:
                st.session_state[k]=False if k=='logged_in' else (None if k!='user_name' else "")
            st.session_state['chat_messages']=[]
            st.rerun()

    # ══════════════════════════════════════════
    #  DASHBOARD
    # ══════════════════════════════════════════
    if "Dashboard" in menu:
        phdr("🚀","Sentiment Dashboard","Live overview of all review intelligence")
        if st.session_state['selected_batch_id']:
            st.info(f"🔍 Filtered: **{st.session_state['selected_batch_name']}**")
        m=get_metrics(st.session_state['selected_batch_id'])
        if m:
            # KPI Row
            c1,c2,c3,c4=st.columns(4)
            with c1:
                st.metric("📝 Total Reviews", m["total_reviews"])
            with c2:
                st.metric("📦 Batches", m["total_batches"])
            with c3:
                st.metric("📈 Avg Polarity", m["avg_polarity"])
            with c4:
                pos=m["sentiment_breakdown"].get("Positive",0)
                tot=m["total_reviews"] or 1
                st.metric("😊 Positive Rate", f"{round(pos/tot*100,1)}%", f"{pos} reviews")

            sdiv("TREND & DISTRIBUTION")
            c1,c2=st.columns([1.3,1])
            with c1:
                st.markdown('<div class="panel"><div class="panel-title">Reviews Over Last 7 Days</div>',unsafe_allow_html=True)
                dd=pd.DataFrame(m["daily_data"])
                st.plotly_chart(area_chart(dd,"date","count"),use_container_width=True)
                st.markdown('</div>',unsafe_allow_html=True)
            with c2:
                st.markdown('<div class="panel"><div class="panel-title">Sentiment Split</div>',unsafe_allow_html=True)
                bd=m["sentiment_breakdown"]
                pie_df=pd.DataFrame({"Sentiment":list(bd.keys()),"Count":list(bd.values())})
                st.plotly_chart(spie(pie_df,'Sentiment'),use_container_width=True)
                st.markdown('</div>',unsafe_allow_html=True)

            sdiv("REVIEW SOURCES")
            s1,s2,s3=st.columns(3)
            s1.metric("🔎 Single Reviews",m["single_count"])
            s2.metric("📂 Batch Reviews",m["batch_count"])
            s3.metric("🌐 Scraped Reviews",m.get("scraped_count",0))
        else:
            st.markdown("""<div style="text-align:center;padding:60px 20px;">
                <div style="font-size:3rem;margin-bottom:14px;">⚡</div>
                <div style="font-size:1.1rem;font-weight:600;color:#475569;margin-bottom:8px;">Backend Not Connected</div>
                <div style="font-size:0.85rem;color:#334155;">Start FastAPI on port 8000 then refresh</div>
            </div>""",unsafe_allow_html=True)

    # ══════════════════════════════════════════
    #  SINGLE ANALYSIS
    # ══════════════════════════════════════════
    elif "Single Analysis" in menu:
        phdr("🔎","Single Review Analysis","Analyze any review in real-time with AI")
        c1,c2=st.columns(2)
        with c1: cat=st.selectbox("🏷️ Product Category",CATEGORIES,key="sc")
        with c2: pname=st.text_input("📦 Product Name",placeholder="e.g. JBL Earbuds Pro",key="sp")
        review=st.text_area("✍️ Paste your review here:",height=155,
            placeholder="Type or paste any customer review — supports 50+ languages automatically…")

        col_btn,_=st.columns([1,4])
        with col_btn:
            run=st.button("🔍 Analyze Now",use_container_width=True)

        if run:
            if review:
                pn=pname.strip() or "General"
                p_text,lang=preprocess(review)
                with st.spinner("Running sentiment engine…"):
                    try:
                        r=requests.post(f"{API_URL}/analyze",json={"text":p_text,"model_name":model,"category":cat,"product_name":pn},headers=auth_headers())
                        if r.status_code==401: handle_unauthorized()
                        if r.status_code==200:
                            d=r.json(); sent,pol,conf=d['sentiment'],d['polarity'],d['confidence']
                        else: sent,pol,conf="Error",0,0
                    except: sent,pol,conf="Connection Error",0,0

                cmap={
                    "Positive":("#10b981","rgba(16,185,129,0.1)","rgba(16,185,129,0.35)","😊","#10b981"),
                    "Neutral": ("#6366f1","rgba(99,102,241,0.1)","rgba(99,102,241,0.35)","😐","#6366f1"),
                    "Negative":("#ef4444","rgba(239,68,68,0.1)","rgba(239,68,68,0.35)","😡","#ef4444"),
                }
                c,bg,bd,icon,glow=cmap.get(sent,("#6366f1","rgba(99,102,241,0.1)","rgba(99,102,241,0.35)","🔍","#6366f1"))

                st.markdown(f"""
                <div style="background:{bg};border:1.5px solid {bd};border-radius:20px;
                            padding:38px 28px;text-align:center;margin:18px 0;
                            box-shadow:0 0 40px {bg},inset 0 1px 0 rgba(255,255,255,0.05);">
                    <div style="font-size:0.7rem;color:{c};font-weight:700;letter-spacing:2.5px;margin-bottom:12px;opacity:0.8;">
                        SENTIMENT VERDICT
                    </div>
                    <div style="font-size:4rem;margin-bottom:8px;filter:drop-shadow(0 0 16px {glow}60);">{icon}</div>
                    <div style="font-size:2.4rem;font-weight:900;color:{c};margin-bottom:22px;
                                text-shadow:0 0 30px {glow}40;">{sent.upper()}</div>
                    <div style="display:flex;justify-content:center;gap:8px;flex-wrap:wrap;">
                        <span style="background:rgba(255,255,255,0.04);border:1px solid rgba(255,255,255,0.08);border-radius:50px;padding:5px 15px;font-size:0.79rem;color:#64748b;">🤖 {model}</span>
                        <span style="background:rgba(255,255,255,0.04);border:1px solid rgba(255,255,255,0.08);border-radius:50px;padding:5px 15px;font-size:0.79rem;color:#64748b;">🌐 {lang.upper()}</span>
                        <span style="background:rgba(255,255,255,0.04);border:1px solid rgba(255,255,255,0.08);border-radius:50px;padding:5px 15px;font-size:0.79rem;color:#64748b;">🏷️ {cat}</span>
                        <span style="background:rgba(255,255,255,0.04);border:1px solid rgba(255,255,255,0.08);border-radius:50px;padding:5px 15px;font-size:0.79rem;color:#64748b;">📦 {pn}</span>
                    </div>
                </div>""",unsafe_allow_html=True)

                sdiv("SCORES & FEEDBACK")
                m1,m2,m3,m4=st.columns(4)
                m1.metric("📊 Polarity",round(pol,3))
                m2.metric("🎯 Confidence",f"{round(conf*100,1)}%")
                m3.metric("📝 Words",len(review.split()))
                m4.metric("🔤 Chars",len(review))

                ca,cb=st.columns([2.5,1])
                with ca:
                    st.markdown('<div class="panel"><div class="panel-title">Score Breakdown</div>',unsafe_allow_html=True)
                    fig=go.Figure()
                    fig.add_trace(go.Bar(name='Polarity',x=['Polarity'],y=[pol],
                        marker=dict(color='#7c3aed',line=dict(width=0)),text=[round(pol,3)],textposition='outside'))
                    fig.add_trace(go.Bar(name='Confidence',x=['Confidence'],y=[conf],
                        marker=dict(color='#06b6d4',line=dict(width=0)),text=[round(conf,3)],textposition='outside'))
                    fig.update_layout(**PLT,height=160,showlegend=True,bargap=0.5,
                        legend=dict(font=dict(color='#64748b',size=10)),
                        yaxis=dict(range=[-1,1.2],gridcolor='rgba(124,58,237,0.08)',color='#475569'),
                        xaxis=dict(showgrid=False,color='#475569'))
                    fig.update_traces(textfont=dict(color='#94a3b8',size=11))
                    st.plotly_chart(fig,use_container_width=True)
                    st.markdown('</div>',unsafe_allow_html=True)
                with cb:
                    st.markdown('<div class="panel"><div class="panel-title">Feedback Loop</div>',unsafe_allow_html=True)
                    st.markdown("<div style='height:8px'></div>",unsafe_allow_html=True)
                    if st.button("✅ AI is Correct",use_container_width=True): st.success("Logged ✓")
                    if st.button("❌ Mark as Wrong",use_container_width=True): st.error("Flagged ✗")
                    st.markdown('</div>',unsafe_allow_html=True)
            else:
                st.warning("Enter a review to analyze.")

    # ══════════════════════════════════════════
    #  BATCH PROCESSING
    # ══════════════════════════════════════════
    elif "Batch Processing" in menu:
        phdr("📂","Batch Processing","Analyze thousands of reviews in one shot")
        cat=st.selectbox("🏷️ Product Category",CATEGORIES,key="bc")
        uf=st.file_uploader("📤 Upload CSV — needs a `text` or `review` column",type=["csv"])
        if uf:
            df=pd.read_csv(uf)
            st.markdown(f"""<div style="background:rgba(124,58,237,0.06);border:1px solid rgba(124,58,237,0.18);
                border-radius:10px;padding:12px 18px;margin-bottom:14px;">
                📋 Loaded <b style="color:#a78bfa;">{len(df):,}</b> rows from
                <code style="background:rgba(124,58,237,0.12);padding:2px 8px;border-radius:6px;color:#22d3ee;font-family:'JetBrains Mono',monospace;">{uf.name}</code>
            </div>""",unsafe_allow_html=True)

            sdiv("PREVIEW")
            st.dataframe(df.head(5),use_container_width=True)

            if st.button("🚀 Run Batch Analysis",use_container_width=False):
                rl=df['text'].astype(str).tolist() if 'text' in df.columns else (df['review'].astype(str).tolist() if 'review' in df.columns else df.iloc[:,0].astype(str).tolist())
                pl=df['product'].astype(str).tolist() if 'product' in df.columns else []
                with st.spinner(f"Analyzing {len(rl):,} reviews…"):
                    try:
                        r=requests.post(f"{API_URL}/batch",json={"reviews":rl,"model_name":model,"filename":uf.name,"category":cat,"products":pl},headers=auth_headers())
                        if r.status_code==401: handle_unauthorized()
                        if r.status_code==200:
                            d=r.json(); rdf=pd.DataFrame(d["results"]); bid=d['batch_id']
                            st.success(f"✅ Batch #{bid} complete — {len(rdf):,} reviews analyzed")
                            st.session_state['selected_batch_id']=bid
                            st.session_state['selected_batch_name']=f"Batch #{bid} — {uf.name}"

                            pos=(rdf['sentiment']=='Positive').sum()
                            neg=(rdf['sentiment']=='Negative').sum()
                            neu=(rdf['sentiment']=='Neutral').sum()
                            x1,x2,x3=st.columns(3)
                            x1.metric("😊 Positive",pos,f"{round(pos/len(rdf)*100,1)}%")
                            x2.metric("😐 Neutral",neu,f"{round(neu/len(rdf)*100,1)}%")
                            x3.metric("😡 Negative",neg,f"{round(neg/len(rdf)*100,1)}%")
                            sdiv("RESULTS")
                            c1,c2=st.columns(2)
                            with c1: st.plotly_chart(sbar(rdf),use_container_width=True)
                            with c2: st.plotly_chart(spie(rdf),use_container_width=True)
                            st.dataframe(rdf,use_container_width=True)
                            st.download_button("📥 Download CSV",rdf.to_csv(index=False).encode(),"batch_results.csv","text/csv")
                        else: st.error(f"Backend error: {r.text}")
                    except Exception as e: st.error(f"Error: {e}")

    # ══════════════════════════════════════════
    #  WEB SCRAPER
    # ══════════════════════════════════════════
    elif "Web Scraper" in menu:
        phdr("🌐","Web Scraper","Scrape & analyze ecommerce reviews live")
        c1,c2=st.columns([1.6,1])
        with c1:
            st.markdown("<div style='font-weight:600;color:#94a3b8;font-size:0.85rem;margin-bottom:10px;'>📖 Quick Guide</div>",unsafe_allow_html=True)
            for i,t in enumerate(["Open any ecommerce site (Daraz, Amazon…)",
                "Navigate to a specific product page","Copy the full URL from address bar",
                "Paste below and configure options","Click Scrape & Analyze"],1):
                st.markdown(f'<div class="astep"><div class="astep-n">{i}</div><div style="font-size:0.84rem;color:#64748b;">{t}</div></div>',unsafe_allow_html=True)
        with c2:
            st.markdown('<div class="panel"><div class="panel-title">✅ Supported Platforms</div>',unsafe_allow_html=True)
            for p in ["Daraz","Amazon","AliExpress","Noon","Flipkart","eBay","Any ecommerce site"]:
                st.markdown(f'<div class="plat-pill">✅ {p}</div>',unsafe_allow_html=True)
            st.markdown('</div>',unsafe_allow_html=True)

        st.warning("⚠️ Use a **product detail page** URL — not a category or search page.")
        url=st.text_input("🔗 Product URL",placeholder="https://www.daraz.pk/products/example.html")
        if url:
            pm={"daraz":"🛒 Daraz","amazon":"🛒 Amazon","aliexpress":"🛒 AliExpress","noon":"🛒 Noon","flipkart":"🛒 Flipkart","ebay":"🛒 eBay"}
            det=next((v for k,v in pm.items() if k in url.lower()),None)
            if det: st.info(f"Detected Platform: **{det}**")
            elif url.startswith("http"): st.info("Generic ecommerce URL detected.")

        c1,c2,c3=st.columns(3)
        with c1: pages=st.selectbox("📄 Pages to Scrape",[1,2,3,4,5],index=1); st.caption("1 page ≈ 20 reviews")
        with c2: sc_cat=st.selectbox("🏷️ Category",CATEGORIES,key="scc")
        with c3: st.markdown("<div style='height:28px'></div>",unsafe_allow_html=True); run_scrape=st.button("🚀 Scrape & Analyze",use_container_width=True)

        if run_scrape:
            if not url: st.warning("Paste a URL.")
            elif not url.startswith("http"): st.error("Invalid URL — needs https://")
            else:
                with st.spinner("🔄 Scraping reviews… this may take 30–60 seconds…"):
                    try:
                        r=requests.post(f"{API_URL}/scrape-and-analyze",json={"url":url,"max_pages":pages,"model_name":model,"category":sc_cat},timeout=90,headers=auth_headers())
                        if r.status_code==401: handle_unauthorized()
                        if r.status_code==200:
                            d=r.json(); rdf=pd.DataFrame(d["results"]); bid=d["batch_id"]; plat=d["platform"].upper()
                            st.success(f"✅ Scraped **{d['total']}** reviews from **{plat}** | Batch #{bid}")
                            st.session_state['selected_batch_id']=bid
                            st.session_state['selected_batch_name']=f"Batch #{bid} — {plat}"
                            m1,m2,m3=st.columns(3)
                            m1.metric("😊 Positive",(rdf['sentiment']=='Positive').sum())
                            m2.metric("😐 Neutral",(rdf['sentiment']=='Neutral').sum())
                            m3.metric("😡 Negative",(rdf['sentiment']=='Negative').sum())
                            sdiv("SCRAPED RESULTS")
                            c1,c2=st.columns(2)
                            with c1: st.plotly_chart(sbar(rdf),use_container_width=True)
                            with c2: st.plotly_chart(spie(rdf),use_container_width=True)
                            st.dataframe(rdf,use_container_width=True)
                            st.download_button("📥 Download CSV",rdf.to_csv(index=False).encode(),f"{plat.lower()}_reviews.csv","text/csv")
                        elif r.status_code==400: st.error(r.json().get('detail','Scrape failed.'))
                        elif r.status_code==404: st.warning("No reviews found on this page.")
                        else: st.error(f"Error {r.status_code}: {r.text}")
                    except requests.exceptions.Timeout: st.error("Timed out. Try fewer pages.")
                    except Exception as e: st.error(f"Error: {e}")

    # ══════════════════════════════════════════
    #  BATCH HISTORY
    # ══════════════════════════════════════════
    elif "Batch History" in menu:
        phdr("📋","Batch History","Browse, load, and manage all your batches")
        cx,cy=st.columns([4,1])
        with cx:
            if st.button("🔄 Refresh"): st.rerun()
        with cy:
            if st.button("🌐 Show All"):
                st.session_state['selected_batch_id']=None; st.session_state['selected_batch_name']="All Data"; st.rerun()

        batches=get_all_batches()
        if not batches:
            st.markdown("""<div style="text-align:center;padding:50px 20px;">
                <div style="font-size:2.5rem;margin-bottom:12px;">📦</div>
                <div style="color:#475569;font-weight:600;">No batches yet</div>
                <div style="color:#334155;font-size:0.85rem;margin-top:4px;">Run a batch or scrape analysis to get started</div>
            </div>""",unsafe_allow_html=True)
        else:
            st.markdown(f"<div style='color:#475569;font-size:0.83rem;margin-bottom:16px;'><b style='color:#a78bfa;'>{len(batches)}</b> total batches</div>",unsafe_allow_html=True)
            for b in batches:
                active=st.session_state['selected_batch_id']==b['batch_id']
                ac="brow brow-active" if active else "brow"
                al=" ✅ Active" if active else ""
                pos=b['sentiment_breakdown'].get('Positive',0)
                neu=b['sentiment_breakdown'].get('Neutral',0)
                neg=b['sentiment_breakdown'].get('Negative',0)
                tot_r=b['review_count'] or 1
                pp=round(pos/tot_r*100); np_=round(neg/tot_r*100)

                st.markdown(f"""
                <div class="{ac}">
                    <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:6px;">
                        <div>
                            <span style="font-weight:700;color:#e2e8f0;font-size:0.92rem;">
                                📦 Batch #{b['batch_id']} — {b['filename']}{al}
                            </span>
                        </div>
                        <span style="font-size:0.72rem;color:#334155;">{b['created_at']}</span>
                    </div>
                    <div style="font-size:0.78rem;color:#475569;margin-bottom:10px;">
                        🏷️ {b['category']} &nbsp;·&nbsp; 💬 {b['review_count']:,} reviews
                    </div>
                    <div style="display:flex;height:5px;border-radius:50px;overflow:hidden;gap:1px;margin-bottom:6px;">
                        <div style="width:{pp}%;background:#10b981;"></div>
                        <div style="width:{round(neu/tot_r*100)}%;background:#4f46e5;"></div>
                        <div style="width:{np_}%;background:#ef4444;"></div>
                    </div>
                    <div style="display:flex;gap:14px;">
                        <span style="color:#34d399;font-size:0.76rem;font-weight:500;">😊 {pos}</span>
                        <span style="color:#818cf8;font-size:0.76rem;font-weight:500;">😐 {neu}</span>
                        <span style="color:#f87171;font-size:0.76rem;font-weight:500;">😡 {neg}</span>
                    </div>
                </div>""",unsafe_allow_html=True)

                bc1,bc2,_=st.columns([1.1,1.1,5])
                with bc1:
                    if st.button("📂 Load",key=f"l{b['batch_id']}"):
                        st.session_state['selected_batch_id']=b['batch_id']
                        st.session_state['selected_batch_name']=f"Batch #{b['batch_id']} — {b['filename']}"
                        st.rerun()
                with bc2:
                    if st.button("🗑️ Del",key=f"d{b['batch_id']}"):
                        try:
                            r=requests.delete(f"{API_URL}/batches/{b['batch_id']}",headers=auth_headers())
                            if r.status_code==401: handle_unauthorized()
                            if r.status_code==200:
                                if st.session_state['selected_batch_id']==b['batch_id']:
                                    st.session_state['selected_batch_id']=None; st.session_state['selected_batch_name']="All Data"
                                time.sleep(0.4); st.rerun()
                        except Exception as e: st.error(f"Error: {e}")

                if active:
                    with st.expander(f"📄 Reviews in Batch #{b['batch_id']}",expanded=True):
                        revs=get_batch_reviews(b['batch_id'])
                        if revs:
                            rdf=pd.DataFrame(revs)
                            sdiv("CHARTS")
                            c1,c2=st.columns(2)
                            with c1: st.plotly_chart(sbar(rdf),use_container_width=True)
                            with c2: st.plotly_chart(spie(rdf),use_container_width=True)
                            sdiv("DATA")
                            st.dataframe(rdf,use_container_width=True)
                            st.download_button(f"📥 Export Batch #{b['batch_id']}",rdf.to_csv(index=False).encode(),f"batch_{b['batch_id']}.csv","text/csv",key=f"dl{b['batch_id']}")

    # ══════════════════════════════════════════
    #  ASPECT ANALYSIS — FULL FEATURED
    # ══════════════════════════════════════════
    elif "Aspect Analysis" in menu:
        phdr("📊","Aspect-Based Sentiment","Deep dive into what customers feel about each product dimension")

        ASPECTS={
            "🔋 Battery":  (["battery","charge","power","mah","drain"],"#f59e0b"),
            "🏗️ Build Quality": (["quality","build","material","durability","sturdy","solid"],"#8b5cf6"),
            "💰 Value":    (["price","cost","expensive","cheap","value","worth","money"],"#06b6d4"),
            "🎨 Design":   (["design","look","appearance","style","color","aesthetic","beautiful"],"#ec4899"),
            "🚚 Delivery": (["delivery","shipping","arrived","package","box","days"],"#10b981"),
            "⚡ Performance":(["speed","fast","slow","performance","lag","smooth","work"],"#f97316"),
            "🎧 Sound":    (["sound","audio","bass","treble","noise","volume","quality"],"#22d3ee"),
        }

        if st.session_state['selected_batch_id']:
            st.info(f"🔍 **{st.session_state['selected_batch_name']}**")
            revs=get_batch_reviews(st.session_state['selected_batch_id'])
            if revs:
                rdf=pd.DataFrame(revs)
                asp_rows=[]
                for asp,(kws,clr) in ASPECTS.items():
                    mask=rdf['review'].str.lower().str.contains('|'.join(kws),na=False)
                    matches=rdf[mask]
                    avg=round(matches['polarity'].mean(),2) if not matches.empty else 0.0
                    cnt=len(matches)
                    asp_rows.append({"Aspect":asp,"Score":avg,"Mentions":cnt,"Color":clr})
                adf=pd.DataFrame(asp_rows).sort_values("Score",ascending=False)

                sdiv("ASPECT RADAR")
                radar_df=adf.copy()
                fig=go.Figure()
                fig.add_trace(go.Scatterpolar(
                    r=[(s+1)/2 for s in radar_df['Score'].tolist()],
                    theta=radar_df['Aspect'].tolist(),
                    fill='toself',name='Sentiment',
                    line=dict(color='#7c3aed',width=2),
                    fillcolor='rgba(124,58,237,0.12)',
                    marker=dict(color='#a78bfa',size=7)
                ))
                fig.update_layout(**PLT,height=340,
                    polar=dict(
                        radialaxis=dict(visible=True,range=[0,1],tickfont=dict(color='#475569',size=9),
                            gridcolor='rgba(124,58,237,0.12)',linecolor='rgba(124,58,237,0.12)'),
                        angularaxis=dict(tickfont=dict(color='#94a3b8',size=11),
                            gridcolor='rgba(124,58,237,0.1)',linecolor='rgba(124,58,237,0.15)'),
                        bgcolor='rgba(0,0,0,0)'
                    ),showlegend=False)
                c1,c2=st.columns([1,1.4])
                with c1: st.plotly_chart(fig,use_container_width=True)
                with c2:
                    sdiv("BAR BREAKDOWN")
                    fig2=px.bar(adf.sort_values("Score"),y="Aspect",x="Score",orientation='h',
                        color="Score",color_continuous_scale=[[0,"#ef4444"],[0.5,"#f59e0b"],[1,"#10b981"]],
                        range_x=[-1,1],range_color=[-1,1])
                    fig2.update_layout(**PLT,height=300,coloraxis_showscale=False,
                        xaxis=dict(tickvals=[-1,-0.5,0,0.5,1],ticktext=["−1","−0.5","0","0.5","1"],
                            gridcolor='rgba(124,58,237,0.08)',color='#475569'),
                        yaxis=dict(showgrid=False,color='#94a3b8'))
                    fig2.update_traces(marker_line_width=0)
                    st.plotly_chart(fig2,use_container_width=True)

                sdiv("ASPECT CARDS")
                cols=st.columns(2)
                for i,(_,row) in enumerate(adf.iterrows()):
                    sc=row['Score']; clr=row['Color']
                    if sc>0.1:   lbl,lclr="Positive","#10b981"
                    elif sc<-0.1:lbl,lclr="Negative","#ef4444"
                    else:         lbl,lclr="Neutral","#6366f1"
                    pct=int(min(max((sc+1)/2*100,0),100))
                    with cols[i%2]:
                        st.markdown(f"""
                        <div class="aspect-row">
                            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
                                <span style="font-weight:600;color:#e2e8f0;font-size:0.88rem;">{row['Aspect']}</span>
                                <div style="display:flex;align-items:center;gap:8px;">
                                    <span style="font-size:0.72rem;color:#475569;">💬 {row['Mentions']} mentions</span>
                                    <span style="background:{lclr}18;color:{lclr};border:1px solid {lclr}40;
                                                 padding:2px 10px;border-radius:50px;font-size:0.72rem;font-weight:700;">
                                        {sc:+.2f} {lbl}
                                    </span>
                                </div>
                            </div>
                            <div class="aspect-prog">
                                <div class="aspect-fill" style="width:{pct}%;background:linear-gradient(90deg,{clr},{lclr});box-shadow:0 0 8px {clr}50;"></div>
                            </div>
                        </div>""",unsafe_allow_html=True)
            else: st.warning("No reviews in this batch.")
        else:
            # Demo static data
            demo_asp=[
                ("🔋 Battery",0.78,"#f59e0b",48),("🏗️ Build Quality",0.62,"#8b5cf6",31),
                ("💰 Value",0.15,"#06b6d4",55),("🎨 Design",0.92,"#ec4899",27),
                ("🚚 Delivery",-0.45,"#10b981",19),("⚡ Performance",-0.28,"#f97316",42),
                ("🎧 Sound",0.55,"#22d3ee",33)
            ]
            fig=go.Figure()
            fig.add_trace(go.Scatterpolar(
                r=[(s+1)/2 for _,s,_,_ in demo_asp],
                theta=[a for a,_,_,_ in demo_asp],
                fill='toself',line=dict(color='#7c3aed',width=2),
                fillcolor='rgba(124,58,237,0.12)',
                marker=dict(color='#a78bfa',size=7)
            ))
            fig.update_layout(**PLT,height=340,
                polar=dict(
                    radialaxis=dict(visible=True,range=[0,1],tickfont=dict(color='#475569',size=9),
                        gridcolor='rgba(124,58,237,0.12)',linecolor='rgba(124,58,237,0.12)'),
                    angularaxis=dict(tickfont=dict(color='#94a3b8',size=11),
                        gridcolor='rgba(124,58,237,0.1)',linecolor='rgba(124,58,237,0.15)'),
                    bgcolor='rgba(0,0,0,0)'
                ),showlegend=False)
            sdiv("ASPECT RADAR — Demo Data")
            c1,c2=st.columns([1,1.4])
            with c1: st.plotly_chart(fig,use_container_width=True)
            with c2:
                for asp,sc,clr,cnt in demo_asp:
                    pct=int(min(max((sc+1)/2*100,0),100))
                    lbl="Positive" if sc>0.1 else ("Negative" if sc<-0.1 else "Neutral")
                    lclr="#10b981" if sc>0.1 else ("#ef4444" if sc<-0.1 else "#6366f1")
                    st.markdown(f"""
                    <div class="aspect-row">
                        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
                            <span style="font-weight:600;color:#e2e8f0;font-size:0.86rem;">{asp}</span>
                            <div style="display:flex;gap:8px;align-items:center;">
                                <span style="font-size:0.71rem;color:#475569;">💬 {cnt}</span>
                                <span style="background:{lclr}18;color:{lclr};border:1px solid {lclr}40;
                                             padding:2px 10px;border-radius:50px;font-size:0.71rem;font-weight:700;">{sc:+.2f}</span>
                            </div>
                        </div>
                        <div class="aspect-prog">
                            <div class="aspect-fill" style="width:{pct}%;background:linear-gradient(90deg,{clr},{lclr});box-shadow:0 0 8px {clr}50;"></div>
                        </div>
                    </div>""",unsafe_allow_html=True)
            st.info("💡 Load a batch from **Batch History** to see real aspect data.")

    # ══════════════════════════════════════════
    #  PRODUCT INTELLIGENCE — FULL FEATURED
    # ══════════════════════════════════════════
    elif "Product Intelligence" in menu:
        phdr("📈","Product Intelligence","Full market analysis, scoring & competitive ranking")

        def build_cards(rdf):
            if 'product' not in rdf.columns: rdf=rdf.copy(); rdf['product']='General'
            cards=[]
            for pn,pdf in rdf.groupby('product'):
                tot=len(pdf); pos=(pdf['sentiment']=='Positive').sum()
                neg=(pdf['sentiment']=='Negative').sum(); neu=(pdf['sentiment']=='Neutral').sum()
                pol=round(pdf['polarity'].mean(),2); sc=round(pol*100,1)
                cat=pdf['category'].iloc[0] if 'category' in pdf.columns else "General"
                stars=max(1.0,min(5.0,round(((pol+1)/2)*4+1,1)))
                trend="Rising" if sc>30 else ("Falling" if sc<0 else "Stable")
                cards.append({"name":pn,"category":cat,"score":sc,"reviews":tot,
                    "pos":pos,"neg":neg,"neu":neu,
                    "pos_pct":round(pos/tot*100,1),"neg_pct":round(neg/tot*100,1),"neu_pct":round(neu/tot*100,1),
                    "stars":stars,"trend":trend,"pol":pol})
            return sorted(cards,key=lambda x:x['score'],reverse=True)

        def prod_card_html(p,rank):
            st_lbl,st_badge=prod_status(p["score"])
            stars_str="⭐"*int(p["stars"])+f" {p['stars']}/5"
            tc={"Rising":"#10b981","Falling":"#ef4444","Stable":"#6366f1"}[p['trend']]
            ti={"Rising":"📈","Falling":"📉","Stable":"➡️"}[p['trend']]
            tcls={"Rising":"trend-up","Falling":"trend-dn","Stable":"trend-st"}[p['trend']]
            rank_clr=["#fbbf24","#94a3b8","#f97316"][rank-1] if rank<=3 else "#334155"
            score_color="#10b981" if p['score']>50 else ("#ef4444" if p['score']<0 else "#f59e0b")
            return f"""
            <div class="prod-card">
                <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:14px;">
                    <div style="display:flex;align-items:flex-start;gap:12px;">
                        <div style="background:rgba(255,255,255,0.04);border:1px solid rgba(255,255,255,0.08);
                                    border-radius:8px;padding:6px 10px;font-size:0.72rem;font-weight:700;color:{rank_clr};">
                            #{rank}
                        </div>
                        <div>
                            <span class="badge {st_badge}">{st_lbl}</span>
                            <div style="font-size:1rem;font-weight:700;color:#f1f5f9;margin:7px 0 3px;">{p['name']}</div>
                            <span style="font-size:0.76rem;color:#475569;">🏷️ {p['category']}</span>
                        </div>
                    </div>
                    <div style="text-align:right;">
                        <div style="font-size:2rem;font-weight:900;color:{score_color};
                                    text-shadow:0 0 20px {score_color}40;line-height:1;">{p['score']}</div>
                        <div style="font-size:0.66rem;color:#334155;margin-top:1px;">SCORE</div>
                    </div>
                </div>
                <div style="display:flex;gap:7px;flex-wrap:wrap;margin-bottom:13px;">
                    <span class="chip">⭐ {stars_str}</span>
                    <span class="chip">💬 {p['reviews']:,}</span>
                    <span class="{tcls}">{ti} {p['trend']}</span>
                </div>
                <div style="font-size:0.7rem;color:#334155;margin-bottom:4px;text-transform:uppercase;letter-spacing:0.5px;">Sentiment Mix</div>
                <div class="sbar-wrap">
                    <div class="sbar-pos" style="width:{int(p['pos_pct'])}%;"></div>
                    <div class="sbar-neu" style="width:{int(p['neu_pct'])}%;"></div>
                    <div class="sbar-neg" style="width:{int(p['neg_pct'])}%;"></div>
                </div>
                <div style="display:flex;gap:14px;font-size:0.76rem;color:#475569;margin-top:5px;">
                    <span><span style="color:#10b981;font-weight:600;">{p['pos_pct']}%</span> Pos</span>
                    <span><span style="color:#6366f1;font-weight:600;">{p['neu_pct']}%</span> Neu</span>
                    <span><span style="color:#ef4444;font-weight:600;">{p['neg_pct']}%</span> Neg</span>
                    <span style="margin-left:auto;color:#475569;">Polarity: <b style="color:#a78bfa;">{p['pol']:+.2f}</b></span>
                </div>
            </div>"""

        if st.session_state['selected_batch_id']:
            st.info(f"🔍 **{st.session_state['selected_batch_name']}**")
            revs=get_batch_reviews(st.session_state['selected_batch_id'])
            if revs:
                rdf=pd.DataFrame(revs); tot=len(rdf)
                pos_c=(rdf['sentiment']=='Positive').sum(); neg_c=(rdf['sentiment']=='Negative').sum()
                c1,c2,c3,c4=st.columns(4)
                c1.metric("📝 Total Reviews",tot)
                c2.metric("😊 Positive %",f"{round(pos_c/tot*100,1)}%",f"{pos_c}")
                c3.metric("😡 Negative %",f"{round(neg_c/tot*100,1)}%",f"{neg_c}")
                c4.metric("📈 Avg Polarity",round(rdf['polarity'].mean(),2))

                sdiv("PRODUCT LEADERBOARD")
                cards=build_cards(rdf)
                if len(cards)>=3:
                    top3=cards[:3]
                    colors=["#fbbf24","#94a3b8","#f97316"]
                    medals=["🥇","🥈","🥉"]
                    c1,c2,c3=st.columns(3)
                    for col,p,clr,med in zip([c1,c2,c3],top3,colors,medals):
                        with col:
                            st.markdown(f"""
                            <div style="background:linear-gradient(135deg,#0c0c1a,#111128);border:1px solid {clr}30;
                                        border-top:2px solid {clr};border-radius:14px;padding:18px 16px;
                                        text-align:center;margin-bottom:14px;">
                                <div style="font-size:1.8rem;margin-bottom:8px;">{med}</div>
                                <div style="font-weight:700;color:#f1f5f9;font-size:0.9rem;margin-bottom:4px;">{p['name']}</div>
                                <div style="font-size:1.6rem;font-weight:900;color:{clr};margin-bottom:6px;">{p['score']}</div>
                                <div style="font-size:0.72rem;color:#475569;">{p['reviews']:,} reviews · ⭐{p['stars']}</div>
                            </div>""",unsafe_allow_html=True)

                sdiv("ALL PRODUCT CARDS")
                cols=st.columns(2)
                for i,p in enumerate(cards):
                    with cols[i%2]: st.markdown(prod_card_html(p,i+1),unsafe_allow_html=True)

                sdiv("DISTRIBUTION CHARTS")
                cc1,cc2=st.columns(2)
                with cc1: st.plotly_chart(sbar(rdf),use_container_width=True)
                with cc2: st.plotly_chart(spie(rdf),use_container_width=True)

                sdiv("POLARITY SCATTER")
                if 'product' in rdf.columns:
                    scatter_df=rdf.groupby('product').agg({'polarity':'mean','sentiment':lambda x:x.value_counts().index[0],'review':'count'}).reset_index()
                    scatter_df.columns=['product','avg_polarity','top_sentiment','review_count']
                    fig=px.scatter(scatter_df,x='avg_polarity',y='review_count',color='top_sentiment',
                        size='review_count',hover_data=['product'],color_discrete_map=CC,
                        labels={'avg_polarity':'Average Polarity','review_count':'Review Count'})
                    fig.update_layout(**PLT,height=280,
                        xaxis=dict(gridcolor='rgba(124,58,237,0.08)',color='#475569'),
                        yaxis=dict(gridcolor='rgba(124,58,237,0.08)',color='#475569'))
                    st.plotly_chart(fig,use_container_width=True)
            else: st.warning("No reviews found.")
        else:
            demo=[
                {"name":"Smart Watch Ultra","score":78,"stars":4.6,"reviews":1240,"category":"Electronics","trend":"Rising","pos_pct":80,"neu_pct":12,"neg_pct":8,"pol":0.78,"pos":992,"neg":99,"neu":149},
                {"name":"Pro Wireless Earbuds","score":45,"stars":3.9,"reviews":876,"category":"Electronics","trend":"Stable","pos_pct":58,"neu_pct":24,"neg_pct":18,"pol":0.45,"pos":508,"neg":158,"neu":210},
                {"name":"Gaming Mouse RGB","score":14,"stars":3.1,"reviews":543,"category":"Accessories","trend":"Falling","pos_pct":38,"neu_pct":30,"neg_pct":32,"pol":0.14,"pos":206,"neg":174,"neu":163},
                {"name":"Legacy Headphones","score":-18,"stars":2.3,"reviews":321,"category":"Accessories","trend":"Falling","pos_pct":20,"neu_pct":20,"neg_pct":60,"pol":-0.18,"pos":64,"neg":193,"neu":64},
            ]
            sdiv("PRODUCT LEADERBOARD — Demo")
            cols=st.columns(2)
            for i,p in enumerate(demo):
                with cols[i%2]: st.markdown(prod_card_html(p,i+1),unsafe_allow_html=True)
            st.info("💡 Load a batch from **Batch History** to see live intelligence.")

    # ══════════════════════════════════════════
    #  BAN PRODUCTS — FULL FEATURED
    # ══════════════════════════════════════════
    elif "Ban Products" in menu:
        phdr("🚫","Risk Management","Identify & ban underperforming products automatically")

        threshold=st.session_state['ban_threshold']
        st.markdown(f"""
        <div style="background:rgba(239,68,68,0.06);border:1px solid rgba(239,68,68,0.2);
                    border-radius:10px;padding:12px 18px;margin-bottom:18px;
                    display:flex;align-items:center;justify-content:space-between;">
            <div>
                <span style="color:#f87171;font-weight:600;font-size:0.88rem;">⚠️ Active Ban Threshold</span>
                <span style="color:#475569;font-size:0.8rem;margin-left:10px;">Products scoring below this are flagged for removal</span>
            </div>
            <span style="background:rgba(239,68,68,0.15);color:#ef4444;border:1px solid rgba(239,68,68,0.3);
                         padding:4px 14px;border-radius:50px;font-weight:700;font-size:0.9rem;">{threshold}</span>
        </div>""",unsafe_allow_html=True)

        def classify(rdf):
            if 'product' not in rdf.columns: rdf=rdf.copy(); rdf['product']='General'
            banned,safe=[],[]
            for pn,pdf in rdf.groupby('product'):
                tot=len(pdf); neg=(pdf['sentiment']=='Negative').sum()
                pos=(pdf['sentiment']=='Positive').sum()
                pol=round(pdf['polarity'].mean(),2); sc=round(pol*100,1)
                cat=pdf['category'].iloc[0] if 'category' in pdf.columns else "General"
                trend="Rising" if sc>30 else ("Falling" if sc<0 else "Stable")
                stars=max(1.0,min(5.0,round(((pol+1)/2)*4+1,1)))
                info={"name":pn,"category":cat,"score":sc,"reviews":tot,"neg":neg,"pos":pos,
                      "neg_pct":round(neg/tot*100,1),"pos_pct":round(pos/tot*100,1),
                      "pol":pol,"trend":trend,"stars":stars}
                (banned if sc<=threshold else safe).append(info)
            return banned,safe

        if st.session_state['selected_batch_id']:
            st.info(f"🔍 **{st.session_state['selected_batch_name']}**")
            revs=get_batch_reviews(st.session_state['selected_batch_id'])
            if revs:
                rdf=pd.DataFrame(revs); banned,safe=classify(rdf)
                c1,c2,c3,c4=st.columns(4)
                c1.metric("📦 Total Products",len(banned)+len(safe))
                c2.metric("🚫 Banned",len(banned))
                c3.metric("✅ Safe",len(safe))
                c4.metric("⚠️ Ban Rate",f"{round(len(banned)/(len(banned)+len(safe))*100 if (banned or safe) else 0,1)}%")

                if banned:
                    sdiv(f"BANNED PRODUCTS — {len(banned)} flagged")
                    for p in banned:
                        tc={"Rising":"#10b981","Falling":"#ef4444","Stable":"#6366f1"}[p['trend']]
                        ti={"Rising":"📈","Falling":"📉","Stable":"➡️"}[p['trend']]
                        neg_w=int(p['neg_pct'])
                        st.markdown(f"""
                        <div class="ban-card">
                            <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:12px;">
                                <div>
                                    <div style="font-size:1rem;font-weight:800;color:#ef4444;margin-bottom:4px;">🚫 {p['name']}</div>
                                    <div style="display:flex;gap:8px;flex-wrap:wrap;">
                                        <span style="font-size:0.75rem;color:#9a3412;">🏷️ {p['category']}</span>
                                        <span style="font-size:0.75rem;color:#9a3412;">💬 {p['reviews']:,} reviews</span>
                                        <span style="font-size:0.75rem;color:{tc};">{ti} {p['trend']}</span>
                                    </div>
                                </div>
                                <div style="text-align:right;">
                                    <div style="font-size:1.8rem;font-weight:900;color:#ef4444;line-height:1;text-shadow:0 0 20px rgba(239,68,68,0.4);">{p['score']}</div>
                                    <div style="font-size:0.65rem;color:#7f1d1d;margin-top:1px;">SCORE</div>
                                </div>
                            </div>
                            <div style="display:flex;gap:16px;margin-bottom:10px;">
                                <div style="text-align:center;">
                                    <div style="font-size:1.1rem;font-weight:700;color:#ef4444;">{p['neg']}
                                        <span style="font-size:0.72rem;color:#7f1d1d;">({p['neg_pct']}%)</span>
                                    </div>
                                    <div style="font-size:0.68rem;color:#7f1d1d;text-transform:uppercase;letter-spacing:0.5px;">Negative</div>
                                </div>
                                <div style="text-align:center;">
                                    <div style="font-size:1.1rem;font-weight:700;color:#fbbf24;">⭐ {p['stars']}/5</div>
                                    <div style="font-size:0.68rem;color:#7f1d1d;text-transform:uppercase;letter-spacing:0.5px;">Rating</div>
                                </div>
                                <div style="text-align:center;">
                                    <div style="font-size:1.1rem;font-weight:700;color:#fca5a5;">{p['pol']:+.2f}</div>
                                    <div style="font-size:0.68rem;color:#7f1d1d;text-transform:uppercase;letter-spacing:0.5px;">Polarity</div>
                                </div>
                            </div>
                            <div style="font-size:0.7rem;color:#7f1d1d;margin-bottom:4px;">Negative Severity</div>
                            <div style="background:rgba(255,255,255,0.04);border-radius:50px;height:6px;overflow:hidden;">
                                <div style="width:{neg_w}%;background:linear-gradient(90deg,#ef4444,#f97316);height:100%;border-radius:50px;box-shadow:0 0 8px rgba(239,68,68,0.5);"></div>
                            </div>
                        </div>""",unsafe_allow_html=True)

                    sdiv("RISK REPORT")
                    if st.button("📥 Generate PDF Ban Report",use_container_width=False):
                        try:
                            from fpdf import FPDF
                            pdf=FPDF(); pdf.add_page()
                            pdf.set_font("Arial","B",20); pdf.set_text_color(180,0,0)
                            pdf.cell(0,12,"ReviewSense AI — Risk Management Report",ln=True,align="C")
                            pdf.set_font("Arial","",11); pdf.set_text_color(100,100,100)
                            pdf.cell(0,8,f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}  |  Ban Threshold: {threshold}",ln=True,align="C")
                            pdf.cell(0,8,f"Batch: {st.session_state['selected_batch_name']}",ln=True,align="C")
                            pdf.ln(5); pdf.set_draw_color(180,0,0); pdf.set_line_width(0.8)
                            pdf.line(10,pdf.get_y(),200,pdf.get_y()); pdf.ln(6)
                            for i,p in enumerate(banned):
                                pdf.set_font("Arial","B",13); pdf.set_text_color(180,0,0)
                                pdf.cell(0,9,f"{i+1}. BANNED: {p['name']}",ln=True)
                                pdf.set_font("Arial","",11); pdf.set_text_color(50,50,50)
                                for k,v in [("Category",p['category']),("Score",p['score']),
                                    ("Reviews",p['reviews']),("Negative",f"{p['neg']} ({p['neg_pct']}%)"),
                                    ("Stars",f"{p['stars']}/5"),("Polarity",p['pol']),("Trend",p['trend'])]:
                                    pdf.cell(0,7,f"   {k}: {v}",ln=True)
                                pdf.ln(3)
                            pdf.set_font("Arial","B",12); pdf.set_text_color(0,0,0)
                            pdf.cell(0,9,f"Total Banned: {len(banned)} of {len(banned)+len(safe)} products",ln=True)
                            st.download_button("📄 Download PDF Report",bytes(pdf.output()),
                                f"risk_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf","application/pdf")
                            st.success("✅ PDF ready to download!")
                        except ImportError: st.error("Run: pip install fpdf2")
                        except Exception as e: st.error(f"Error: {e}")
                else:
                    st.success("✅ No products meet the ban threshold in this batch. All products are safe.")

                if safe:
                    sdiv(f"SAFE PRODUCTS — {len(safe)} cleared")
                    cols=st.columns(2)
                    for i,p in enumerate(safe):
                        tc={"Rising":"#10b981","Falling":"#ef4444","Stable":"#6366f1"}[p['trend']]
                        ti={"Rising":"📈","Falling":"📉","Stable":"➡️"}[p['trend']]
                        with cols[i%2]:
                            st.markdown(f"""
                            <div class="safe-card">
                                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
                                    <div>
                                        <div style="font-size:0.95rem;font-weight:700;color:#10b981;margin-bottom:3px;">✅ {p['name']}</div>
                                        <span style="font-size:0.75rem;color:#065f46;">🏷️ {p['category']}</span>
                                    </div>
                                    <div style="text-align:right;">
                                        <div style="font-size:1.5rem;font-weight:800;color:#10b981;line-height:1;text-shadow:0 0 16px rgba(16,185,129,0.4);">{p['score']}</div>
                                        <div style="font-size:0.64rem;color:#064e3b;">SCORE</div>
                                    </div>
                                </div>
                                <div style="display:flex;gap:10px;flex-wrap:wrap;font-size:0.77rem;color:#6ee7b7;">
                                    <span>💬 {p['reviews']:,} reviews</span>
                                    <span>⭐ {p['stars']}/5</span>
                                    <span>😡 {p['neg']} neg ({p['neg_pct']}%)</span>
                                    <span style="color:{tc};">{ti} {p['trend']}</span>
                                </div>
                            </div>""",unsafe_allow_html=True)
            else: st.warning("No reviews found.")
        else:
            demo_ban=[
                {"name":"Cheap USB Hub","score":-45,"category":"Accessories","reviews":198,"neg":145,"pos":12,"neg_pct":73.2,"pos_pct":6.1,"pol":-0.45,"trend":"Falling","stars":1.3},
                {"name":"Generic Power Bank","score":-60,"category":"Electronics","reviews":312,"neg":248,"pos":14,"neg_pct":79.5,"pos_pct":4.5,"pol":-0.60,"trend":"Falling","stars":1.0}
            ]
            sdiv("BANNED PRODUCTS — Demo")
            for p in [x for x in demo_ban if x['score']<=threshold]:
                st.markdown(f"""
                <div class="ban-card">
                    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
                        <div style="font-size:0.98rem;font-weight:800;color:#ef4444;">🚫 {p['name']}</div>
                        <div style="font-size:1.6rem;font-weight:900;color:#ef4444;">{p['score']}</div>
                    </div>
                    <div style="font-size:0.8rem;color:#fca5a5;display:flex;gap:14px;flex-wrap:wrap;">
                        <span>🏷️ {p['category']}</span><span>💬 {p['reviews']}</span>
                        <span>😡 {p['neg']} ({p['neg_pct']}%)</span><span>⭐ {p['stars']}/5</span>
                    </div>
                </div>""",unsafe_allow_html=True)
            st.info("💡 Load a batch from **Batch History** for real-time risk analysis.")

    # ══════════════════════════════════════════
    #  HISTORY
    # ══════════════════════════════════════════
    elif "History" in menu:
        phdr("📜","Analysis History","Full audit trail from MySQL production database")
        cx,_=st.columns([1,5])
        with cx:
            if st.button("🔄 Refresh"): st.rerun()

        hdata=get_history()
        if hdata:
            hdf=pd.DataFrame(hdata)
            if 'product' in hdf.columns: hdf['product']=hdf['product'].fillna('General').replace('','General')
            else: hdf['product']='General'
            cols_order=["timestamp","type","product","text","sentiment","polarity","confidence","model","category"]
            avail=[c for c in cols_order if c in hdf.columns]

            total=len(hdf)
            pos_h=(hdf['sentiment']=='Positive').sum() if 'sentiment' in hdf.columns else 0
            neg_h=(hdf['sentiment']=='Negative').sum() if 'sentiment' in hdf.columns else 0
            c1,c2,c3=st.columns(3)
            c1.metric("📝 Total Records",total)
            c2.metric("😊 Positive",pos_h)
            c3.metric("😡 Negative",neg_h)

            sdiv("RECORDS")
            st.dataframe(hdf[avail],use_container_width=True,hide_index=True)
            st.download_button("📥 Export CSV",hdf[avail].to_csv(index=False).encode(),"history_export.csv","text/csv")
        else:
            st.info("No history found.")

        sdiv("DANGER ZONE")
        d1,d2=st.columns(2)
        with d1:
            st.markdown('<div class="dz-orange"><div style="font-weight:600;color:#f97316;margin-bottom:3px;">🔎 Clear Single Reviews</div><div style="font-size:0.8rem;color:#9a3412;">Removes only single-review entries. Batch data is kept.</div></div>',unsafe_allow_html=True)
            if st.button("🗑️ Clear Single History",use_container_width=True):
                try:
                    r=requests.delete(f"{API_URL}/history/singles",headers=auth_headers())
                    if r.status_code==401: handle_unauthorized()
                    if r.status_code==200: st.success("✅ Cleared!"); time.sleep(0.6); st.rerun()
                    else: st.error("Failed.")
                except Exception as e: st.error(f"Error: {e}")
        with d2:
            st.markdown('<div class="dz-red"><div style="font-weight:600;color:#ef4444;margin-bottom:3px;">💣 Wipe All Data</div><div style="font-size:0.8rem;color:#991b1b;">Permanently deletes ALL records. Cannot be undone.</div></div>',unsafe_allow_html=True)
            if st.button("💣 Wipe All History",use_container_width=True):
                try:
                    r=requests.delete(f"{API_URL}/history/clear",headers=auth_headers())
                    if r.status_code==401: handle_unauthorized()
                    if r.status_code==200:
                        st.success("✅ All wiped!"); st.session_state['selected_batch_id']=None
                        time.sleep(0.6); st.rerun()
                    else: st.error("Failed.")
                except Exception as e: st.error(f"Error: {e}")

    # ══════════════════════════════════════════
    #  SETTINGS
    # ══════════════════════════════════════════
    elif "Settings" in menu:
        phdr("⚙️","Settings","Configure your ReviewSense AI workspace")
        sdiv("ANALYSIS ENGINE")
        st.markdown('<div class="set-panel">',unsafe_allow_html=True)
        st.markdown('<div class="set-title">🌐 Language & Translation</div>',unsafe_allow_html=True)
        st.session_state['enable_translation']=st.checkbox(
            "Auto-translate non-English reviews to English before analysis",
            value=st.session_state['enable_translation'])
        st.markdown('</div>',unsafe_allow_html=True)

        sdiv("RISK ENGINE")
        st.markdown('<div class="set-panel">',unsafe_allow_html=True)
        st.markdown('<div class="set-title">🚫 Ban Threshold</div>',unsafe_allow_html=True)
        st.markdown(f"<div style='font-size:0.82rem;color:#475569;margin-bottom:12px;'>Products with a sentiment score at or below this value are flagged as banned in Risk Management.</div>",unsafe_allow_html=True)
        st.session_state['ban_threshold']=st.slider("",min_value=-100,max_value=0,value=st.session_state['ban_threshold'],label_visibility="collapsed")
        st.markdown(f"""<div style="display:flex;gap:16px;margin-top:10px;">
            <span class="chip">Current: <b style="color:#ef4444;margin-left:4px;">{st.session_state['ban_threshold']}</b></span>
            <span class="chip">Recommended: <b style="color:#f59e0b;margin-left:4px;">-30</b></span>
        </div>""",unsafe_allow_html=True)
        st.markdown('</div>',unsafe_allow_html=True)

        sdiv("ABOUT")
        st.markdown("""
        <div class="set-panel">
            <div style="display:flex;justify-content:space-between;align-items:center;">
                <div>
                    <div style="font-size:1rem;font-weight:700;color:#f1f5f9;margin-bottom:4px;">🧠 ReviewSense AI</div>
                    <div style="font-size:0.8rem;color:#475569;">Advanced Ecommerce Sentiment Intelligence Platform</div>
                    <div style="font-size:0.75rem;color:#334155;margin-top:8px;">
                        Built with FastAPI · Streamlit · MySQL · TextBlob · Plotly
                    </div>
                </div>
                <div style="text-align:right;">
                    <div style="font-size:0.72rem;color:#334155;font-family:'JetBrains Mono',monospace;">v2.0.0</div>
                    <div style="font-size:0.7rem;color:#1e293b;margin-top:2px;">2026</div>
                </div>
            </div>
        </div>""",unsafe_allow_html=True)

    elif "AI Chatbot" in menu:
        phdr("💬","ReviewSense AI Chatbot","Ask questions about your review data")
        for item in st.session_state['chat_messages']:
            with st.chat_message(item['role']):
                st.markdown(item['content'])

        message=st.chat_input("Ask about your customer reviews…")
        if message:
            previous_messages=st.session_state['chat_messages'][-10:]
            st.session_state['chat_messages'].append({"role":"user","content":message})
            with st.chat_message("user"):
                st.markdown(message)
            try:
                response=requests.post(
                    f"{API_URL}/chat",
                    json={
                        "message":message,
                        "history":previous_messages,
                        "batch_id":st.session_state['selected_batch_id'],
                    },
                    headers=auth_headers(),
                    timeout=35,
                )
                if response.status_code==401:
                    handle_unauthorized()
                elif response.status_code==503:
                    st.warning("AI is not configured. Add LLM_API_KEY to backend/.env.")
                elif response.status_code==200:
                    answer=response.json().get("answer","")
                    st.session_state['chat_messages'].append({"role":"assistant","content":answer})
                    st.rerun()
                else:
                    st.warning("The chatbot is temporarily unavailable.")
            except requests.RequestException:
                st.warning("Could not reach the chatbot service. Please try again.")

    elif "Dataset Intelligence" in menu:
        phdr("🧠","Dataset Intelligence","Review data quality in your own review dataset")
        try:
            batches_response=requests.get(
                f"{API_URL}/batches",headers=auth_headers(),timeout=10)
            if batches_response.status_code==401:
                handle_unauthorized()
            elif batches_response.status_code!=200:
                st.warning("Could not load your batches. Please try again.")
            else:
                batches=batches_response.json()
                batch_options={"All reviews":None}
                for batch in batches:
                    batch_id=batch["batch_id"]
                    batch_options[f"{batch.get('filename') or 'Unnamed batch'} (#{batch_id})"]=batch_id
                selected_batch=st.selectbox("Dataset to inspect",list(batch_options))
                selected_batch_id=batch_options[selected_batch]
                if st.button("Analyze dataset",use_container_width=False):
                    params={"batch_id":selected_batch_id} if selected_batch_id is not None else {}
                    response=requests.get(
                        f"{API_URL}/dataset-intelligence",
                        params=params,
                        headers=auth_headers(),
                        timeout=35,
                    )
                    if response.status_code==401:
                        handle_unauthorized()
                    elif response.status_code==200:
                        st.session_state["dataset_intelligence_result"]={
                            "batch_id":selected_batch_id,
                            "data":response.json(),
                        }
                    elif response.status_code==404:
                        st.warning("That batch is unavailable.")
                    else:
                        st.warning("Dataset analysis is temporarily unavailable.")

                saved_result=st.session_state.get("dataset_intelligence_result")
                if saved_result and saved_result["batch_id"]==selected_batch_id:
                    result=saved_result["data"]
                    stats=result["stats"]
                    sdiv("DATA QUALITY OVERVIEW")
                    c1,c2,c3,c4=st.columns(4)
                    c1.metric("Total reviews",stats["total_reviews"])
                    c2.metric("Average length",f'{stats["average_review_length"]} chars')
                    c3.metric("Longest review",f'{stats["longest_review_length"]} chars')
                    c4.metric("Empty or short",stats["empty_or_short_text"])

                    c1,c2,c3=st.columns(3)
                    c1.metric("Duplicate text",stats["duplicate_text"])
                    c2.metric("Non-ASCII reviews",stats["non_ascii_reviews"])
                    c3.metric("Date range",(
                        f'{stats["first_review_date"] or "N/A"} – '
                        f'{stats["last_review_date"] or "N/A"}'
                    ))

                    sdiv("SENTIMENT BALANCE")
                    sentiment=stats["sentiment_balance"]
                    sentiment_rows=[
                        {
                            "Sentiment":label.title(),
                            "Count":sentiment[label]["count"],
                            "Percent":f'{sentiment[label]["percent"]}%',
                        }
                        for label in ("positive","neutral","negative","unlabeled")
                    ]
                    st.bar_chart({
                        label.title():sentiment[label]["count"]
                        for label in ("positive","neutral","negative","unlabeled")
                    })
                    st.dataframe(pd.DataFrame(sentiment_rows),use_container_width=True)

                    sdiv("PER-BATCH BREAKDOWN")
                    if stats["per_batch"]:
                        st.dataframe(pd.DataFrame(stats["per_batch"]),use_container_width=True)
                    else:
                        st.info("No batch reviews are available in this dataset.")

                    sdiv("AI DATA QUALITY SUMMARY")
                    if result["ai_summary"]:
                        st.markdown(result["ai_summary"])
                    elif result["ai_error"]:
                        st.info(result["ai_error"])
        except requests.RequestException:
            st.warning("Could not reach the dataset intelligence service. Please try again.")

    elif "BI Reports" in menu:
        phdr("📊","Business Intelligence Reports","Turn your review metrics into a concise written report")
        try:
            batches_response=requests.get(
                f"{API_URL}/batches",headers=auth_headers(),timeout=10)
            if batches_response.status_code==401:
                handle_unauthorized()
            elif batches_response.status_code!=200:
                st.warning("Could not load your batches. Please try again.")
            else:
                batches=batches_response.json()
                batch_options={"All reviews":None}
                for batch in batches:
                    batch_id=batch["batch_id"]
                    batch_options[f"{batch.get('filename') or 'Unnamed batch'} (#{batch_id})"]=batch_id
                selected_batch=st.selectbox("Dataset to report on",list(batch_options))
                selected_batch_id=batch_options[selected_batch]
                if st.button("Generate BI report"):
                    params={"batch_id":selected_batch_id} if selected_batch_id is not None else {}
                    response=requests.get(
                        f"{API_URL}/reports/summary",
                        params=params,
                        headers=auth_headers(),
                        timeout=35,
                    )
                    if response.status_code==401:
                        handle_unauthorized()
                    elif response.status_code==200:
                        st.session_state["bi_report_result"]={
                            "batch_id":selected_batch_id,
                            "data":response.json(),
                        }
                    elif response.status_code==404:
                        st.warning("That batch is unavailable.")
                    else:
                        st.warning("The BI report is temporarily unavailable.")

                saved_result=st.session_state.get("bi_report_result")
                if saved_result and saved_result["batch_id"]==selected_batch_id:
                    result=saved_result["data"]
                    report=result["report"]
                    sdiv("REPORT OVERVIEW")
                    c1,c2,c3,c4=st.columns(4)
                    c1.metric("Total reviews",report["total_reviews"])
                    c2.metric("Total batches",report["total_batches"])
                    c3.metric(
                        "Average rating",
                        report["average_rating"] if report["average_rating"] is not None else "Not enough data",
                    )
                    c4.metric("Reviews with rating",report["reviews_with_rating"])
                    period=report["period"]
                    st.caption(
                        f"Report period: {period['first_review_date'] or 'not enough data'} "
                        f"to {period['last_review_date'] or 'not enough data'}"
                    )

                    sdiv("SENTIMENT")
                    sentiment_rows=[
                        {
                            "Sentiment":label.title(),
                            "Count":values["count"],
                            "Percent":f'{values["percent"]}%',
                        }
                        for label,values in report["sentiment_breakdown"].items()
                    ]
                    st.dataframe(pd.DataFrame(sentiment_rows),use_container_width=True)

                    sdiv("TOP PRODUCTS")
                    if report["top_products"]:
                        product_rows=[
                            {
                                "Product":product["product_name"],
                                "Reviews":product["review_count"],
                                "Positive %":product["sentiment_percent"]["positive"],
                                "Neutral %":product["sentiment_percent"]["neutral"],
                                "Negative %":product["sentiment_percent"]["negative"],
                                "Unlabeled %":product["sentiment_percent"]["unlabeled"],
                                "Low sample":product["low_sample"],
                            }
                            for product in report["top_products"]
                        ]
                        st.dataframe(pd.DataFrame(product_rows),use_container_width=True)
                    else:
                        st.info("not enough data")

                    sdiv("ASPECTS")
                    if report["aspects"]:
                        st.dataframe(pd.DataFrame(report["aspects"]),use_container_width=True)
                    else:
                        st.info(report["aspect_note"])

                    sdiv("AI REPORT")
                    if result["ai_report"]:
                        st.markdown(result["ai_report"])
                    if result["ai_error"]:
                        st.warning(result["ai_error"])

                    markdown_report=bi_report_markdown(
                        report,
                        result["ai_report"],
                        result["generated_at"],
                        result["ai_error"],
                    )
                    st.download_button(
                        "Download report (.md)",
                        data=markdown_report,
                        file_name="business_intelligence_report.md",
                        mime="text/markdown",
                    )
        except requests.RequestException:
            st.warning("Could not reach the BI reports service. Please try again.")

    elif "Voice of Customer" in menu:
        phdr("🗣️","Voice of Customer","Discover recurring themes and hear real customer feedback")
        try:
            batches_response=requests.get(
                f"{API_URL}/batches",headers=auth_headers(),timeout=10)
            if batches_response.status_code==401:
                handle_unauthorized()
            elif batches_response.status_code!=200:
                st.warning("Could not load your batches. Please try again.")
            else:
                batches=batches_response.json()
                batch_options={"All reviews":None}
                for batch in batches:
                    batch_id=batch["batch_id"]
                    batch_options[f"{batch.get('filename') or 'Unnamed batch'} (#{batch_id})"]=batch_id
                selected_batch=st.selectbox("Reviews to analyze",list(batch_options))
                selected_batch_id=batch_options[selected_batch]
                if st.button("Find customer themes"):
                    params={"batch_id":selected_batch_id} if selected_batch_id is not None else {}
                    response=requests.get(
                        f"{API_URL}/voice-of-customer",
                        params=params,
                        headers=auth_headers(),
                        timeout=35,
                    )
                    if response.status_code==401:
                        handle_unauthorized()
                    elif response.status_code==200:
                        st.session_state["voice_of_customer_result"]={
                            "batch_id":selected_batch_id,
                            "data":response.json(),
                        }
                    elif response.status_code==404:
                        st.warning("That batch is unavailable.")
                    else:
                        st.warning("Voice of Customer analysis is temporarily unavailable.")

                saved_result=st.session_state.get("voice_of_customer_result")
                if saved_result and saved_result["batch_id"]==selected_batch_id:
                    result=saved_result["data"]
                    voc=result["voc"]
                    st.caption(
                        f'{voc["total_reviews"]} reviews · '
                        f'{voc["reviews_with_text"]} with text'
                    )
                    sdiv("TOP CUSTOMER THEMES")
                    theme_rows=[
                        {
                            "Theme":theme["theme"],
                            "Review count":theme["review_count"],
                            "Negative percent":f'{theme["negative_percent"]}%',
                        }
                        for theme in voc["themes"]
                    ]
                    if theme_rows:
                        st.dataframe(pd.DataFrame(theme_rows),use_container_width=True)
                        for theme in voc["themes"]:
                            with st.expander(
                                f'{theme["theme"].title()} · {theme["review_count"]} reviews'
                            ):
                                st.caption(
                                    f'Positive {theme["positive_count"]} · '
                                    f'Negative {theme["negative_count"]} · '
                                    f'Neutral {theme["neutral_count"]} · '
                                    f'Unlabeled {theme["unlabeled_count"]} · '
                                    f'Negative {theme["negative_percent"]}%'
                                )
                                if theme["quotes"]:
                                    st.markdown("**Real review excerpts**")
                                    for quote in theme["quotes"]:
                                        st.write(f"“{quote}”")
                                else:
                                    st.info("No matching review excerpts.")
                    else:
                        st.info("Not enough review text to identify themes.")

                    sdiv("AI VOICE OF CUSTOMER SUMMARY")
                    if result["ai_summary"]:
                        st.markdown(result["ai_summary"])
                    if result["ai_error"]:
                        st.warning(result["ai_error"])
        except requests.RequestException:
            st.warning("Could not reach the Voice of Customer service. Please try again.")

    elif "Product Quality Inspector" in menu:
        phdr("🔎","Product Quality Inspector","Inspect product issues using real evidence from your reviews")
        try:
            batches_response=requests.get(
                f"{API_URL}/batches",headers=auth_headers(),timeout=10)
            if batches_response.status_code==401:
                handle_unauthorized()
            elif batches_response.status_code!=200:
                st.warning("Could not load your batches. Please try again.")
            else:
                batches=batches_response.json()
                batch_options={"All reviews":None}
                for batch in batches:
                    batch_id=batch["batch_id"]
                    batch_options[f"{batch.get('filename') or 'Unnamed batch'} (#{batch_id})"]=batch_id
                selected_batch=st.selectbox("Reviews to inspect",list(batch_options))
                selected_batch_id=batch_options[selected_batch]
                if st.button("Inspect product quality"):
                    params={"batch_id":selected_batch_id} if selected_batch_id is not None else {}
                    response=requests.get(
                        f"{API_URL}/product-quality",
                        params=params,
                        headers=auth_headers(),
                        timeout=35,
                    )
                    if response.status_code==401:
                        handle_unauthorized()
                    elif response.status_code==200:
                        st.session_state["product_quality_result"]={
                            "batch_id":selected_batch_id,
                            "data":response.json(),
                        }
                    elif response.status_code==404:
                        st.warning("That batch is unavailable.")
                    else:
                        st.warning("Product quality analysis is temporarily unavailable.")

                saved_result=st.session_state.get("product_quality_result")
                if saved_result and saved_result["batch_id"]==selected_batch_id:
                    result=saved_result["data"]
                    quality=result["quality"]
                    st.caption(
                        f'{quality["total_products"]} products · '
                        f'low-sample threshold: {quality["low_sample_threshold"]} reviews'
                    )
                    sdiv("PRODUCT FINDINGS")
                    product_rows=[
                        {
                            "Product":product["product"],
                            "Review count":product["review_count"],
                            "Negative percent":f'{product["negative_percent"]}%',
                            "Sample status":(
                                "Too few reviews for a verdict"
                                if product["low_sample"] else "Sufficient sample"
                            ),
                        }
                        for product in quality["products"]
                    ]
                    if product_rows:
                        st.dataframe(pd.DataFrame(product_rows),use_container_width=True)
                        for product in quality["products"]:
                            sample_label=(
                                " · Too few reviews for a verdict"
                                if product["low_sample"] else ""
                            )
                            with st.expander(
                                f'{product["product"]} · {product["review_count"]} reviews{sample_label}'
                            ):
                                st.caption(
                                    f'Positive {product["positive_count"]} · '
                                    f'Negative {product["negative_count"]} · '
                                    f'Neutral {product["neutral_count"]} · '
                                    f'Unlabeled {product["unlabeled_count"]} · '
                                    f'Negative {product["negative_percent"]}%'
                                )
                                st.markdown("**Defect terms from negative reviews**")
                                if product["defect_terms"]:
                                    st.write(", ".join(product["defect_terms"]))
                                else:
                                    st.info("No defect terms found in negative reviews.")
                                st.markdown("**Real negative-review evidence**")
                                if product["evidence"]:
                                    for quote in product["evidence"]:
                                        st.write(f"“{quote}”")
                                else:
                                    st.info("No negative-review evidence for this product.")
                    else:
                        st.info("No product reviews are available in this dataset.")

                    sdiv("AI QUALITY FINDINGS")
                    if result["ai_summary"]:
                        st.markdown(result["ai_summary"])
                    if result["ai_error"]:
                        st.warning(result["ai_error"])
        except requests.RequestException:
            st.warning("Could not reach the Product Quality service. Please try again.")

    elif "Customer Journey" in menu:
        phdr("🧭","Customer Journey","Map real customer feedback across the buying experience")
        try:
            batches_response=requests.get(
                f"{API_URL}/batches",headers=auth_headers(),timeout=10)
            if batches_response.status_code==401:
                handle_unauthorized()
            elif batches_response.status_code!=200:
                st.warning("Could not load your batches. Please try again.")
            else:
                batches=batches_response.json()
                batch_options={"All reviews":None}
                for batch in batches:
                    batch_id=batch["batch_id"]
                    batch_options[f"{batch.get('filename') or 'Unnamed batch'} (#{batch_id})"]=batch_id
                selected_batch=st.selectbox("Reviews to map",list(batch_options))
                selected_batch_id=batch_options[selected_batch]
                if st.button("Analyze customer journey"):
                    params={"batch_id":selected_batch_id} if selected_batch_id is not None else {}
                    response=requests.get(
                        f"{API_URL}/customer-journey",
                        params=params,
                        headers=auth_headers(),
                        timeout=35,
                    )
                    if response.status_code==401:
                        handle_unauthorized()
                    elif response.status_code==200:
                        st.session_state["customer_journey_result"]={
                            "batch_id":selected_batch_id,
                            "data":response.json(),
                        }
                    elif response.status_code==404:
                        st.warning("That batch is unavailable.")
                    else:
                        st.warning("Customer journey analysis is temporarily unavailable.")

                saved_result=st.session_state.get("customer_journey_result")
                if saved_result and saved_result["batch_id"]==selected_batch_id:
                    result=saved_result["data"]
                    journey=result["journey"]
                    c1,c2,c3=st.columns(3)
                    c1.metric("Total reviews",journey["total_reviews"])
                    c2.metric("Classified reviews",journey["classified_reviews"])
                    c3.metric("Unclassified reviews",journey["unclassified_reviews"])
                    date_range=journey["date_range"]
                    if date_range:
                        st.caption(
                            f'Review period: {date_range["first"]} to {date_range["last"]}'
                        )
                    else:
                        st.caption("Review date range unavailable.")

                    sdiv("CUSTOMER JOURNEY STAGES")
                    stage_rows=[
                        {
                            "Stage":stage["stage"].title(),
                            "Review count":stage["review_count"],
                            "Negative percent":f'{stage["negative_percent"]}%',
                        }
                        for stage in journey["stages"]
                    ]
                    st.dataframe(pd.DataFrame(stage_rows),use_container_width=True)
                    for stage in journey["stages"]:
                        with st.expander(
                            f'{stage["stage"].title()} · {stage["review_count"]} reviews'
                        ):
                            st.caption(
                                f'Positive {stage["positive_count"]} · '
                                f'Negative {stage["negative_count"]} · '
                                f'Neutral {stage["neutral_count"]} · '
                                f'Unlabeled {stage["unlabeled_count"]} · '
                                f'Negative {stage["negative_percent"]}%'
                            )
                            st.markdown("**Keywords used**")
                            st.write(", ".join(stage["keywords"]))
                            st.markdown("**Real review evidence**")
                            if stage["evidence"]:
                                for quote in stage["evidence"]:
                                    st.write(f"“{quote}”")
                            else:
                                st.info("No review evidence for this stage.")

                    sdiv("AI JOURNEY SUMMARY")
                    if result["ai_summary"]:
                        st.markdown(result["ai_summary"])
                    if result["ai_error"]:
                        st.warning(result["ai_error"])
        except requests.RequestException:
            st.warning("Could not reach the Customer Journey service. Please try again.")

    elif "Innovation Suggestions" in menu:
        phdr("💡","Innovation Suggestions","Turn customer complaints into grounded product ideas")
        try:
            batches_response=requests.get(
                f"{API_URL}/batches",headers=auth_headers(),timeout=10)
            if batches_response.status_code==401:
                handle_unauthorized()
            elif batches_response.status_code!=200:
                st.warning("Could not load your batches. Please try again.")
            else:
                batches=batches_response.json()
                batch_options={"All reviews":None}
                for batch in batches:
                    batch_id=batch["batch_id"]
                    batch_options[f"{batch.get('filename') or 'Unnamed batch'} (#{batch_id})"]=batch_id
                selected_batch=st.selectbox("Reviews to analyze",list(batch_options))
                selected_batch_id=batch_options[selected_batch]
                if st.button("Generate innovation ideas"):
                    params={"batch_id":selected_batch_id} if selected_batch_id is not None else {}
                    response=requests.get(
                        f"{API_URL}/innovation-suggestions",
                        params=params,
                        headers=auth_headers(),
                        timeout=35,
                    )
                    if response.status_code==401:
                        handle_unauthorized()
                    elif response.status_code==200:
                        st.session_state["innovation_suggestions_result"]={
                            "batch_id":selected_batch_id,
                            "data":response.json(),
                        }
                    elif response.status_code==404:
                        st.warning("That batch is unavailable.")
                    else:
                        st.warning("Innovation suggestions are temporarily unavailable.")

                saved_result=st.session_state.get("innovation_suggestions_result")
                if saved_result and saved_result["batch_id"]==selected_batch_id:
                    result=saved_result["data"]
                    suggestions=result["suggestions"]
                    c1,c2,c3=st.columns(3)
                    c1.metric("Total reviews",suggestions["total_reviews"])
                    c2.metric("Negative reviews",suggestions["negative_reviews"])
                    c3.metric("Reviews with text",suggestions["reviews_with_text"])

                    sdiv("TOP PAIN POINTS")
                    pain_rows=[
                        {
                            "Pain point":point["pain_point"],
                            "Reviews mentioning it":point["review_count"],
                            "Negative percent":f'{point["negative_percent_within_pain_point"]}%',
                        }
                        for point in suggestions["pain_points"]
                    ]
                    if pain_rows:
                        st.dataframe(pd.DataFrame(pain_rows),use_container_width=True)
                        for point in suggestions["pain_points"]:
                            with st.expander(
                                f'{point["pain_point"].title()} · '
                                f'{point["review_count"]} reviews · '
                                f'{point["negative_percent_within_pain_point"]}% negative'
                            ):
                                if point["quotes"]:
                                    st.markdown("**Real negative-review excerpts**")
                                    for quote in point["quotes"]:
                                        st.write(f"“{quote}”")
                                else:
                                    st.info("No negative-review quote available.")
                    else:
                        st.info("No negative-review pain points were found.")

                    sdiv("WEAK PRODUCTS")
                    if suggestions["weak_products"]:
                        st.dataframe(pd.DataFrame(suggestions["weak_products"]),use_container_width=True)
                    else:
                        st.info("No products have enough reviews to rank.")

                    sdiv("LOW-SAMPLE PRODUCTS")
                    if suggestions["low_sample_products"]:
                        st.dataframe(pd.DataFrame(suggestions["low_sample_products"]),use_container_width=True)
                    else:
                        st.info("No low-sample products.")

                    sdiv("AI FEATURE IDEAS")
                    if result["ai_summary"]:
                        st.markdown(result["ai_summary"])
                    if result["ai_error"]:
                        st.warning(result["ai_error"])
        except requests.RequestException:
            st.warning("Could not reach the Innovation Suggestions service. Please try again.")

    elif "Model Performance" in menu:
        phdr("📉","Model Performance","See measured model quality only when labelled test data exists")
        try:
            batches_response=requests.get(
                f"{API_URL}/batches",headers=auth_headers(),timeout=10)
            if batches_response.status_code==401:
                handle_unauthorized()
            elif batches_response.status_code!=200:
                st.warning("Could not load your batches. Please try again.")
            else:
                batches=batches_response.json()
                batch_options={"All reviews":None}
                for batch in batches:
                    batch_id=batch["batch_id"]
                    batch_options[f"{batch.get('filename') or 'Unnamed batch'} (#{batch_id})"]=batch_id
                selected_batch=st.selectbox("Dataset to inspect",list(batch_options))
                selected_batch_id=batch_options[selected_batch]
                if st.button("Analyze model performance"):
                    params={"batch_id":selected_batch_id} if selected_batch_id is not None else {}
                    response=requests.get(
                        f"{API_URL}/model-performance",
                        params=params,
                        headers=auth_headers(),
                        timeout=35,
                    )
                    if response.status_code==401:
                        handle_unauthorized()
                    elif response.status_code==200:
                        st.session_state["model_performance_result"]={
                            "batch_id":selected_batch_id,
                            "data":response.json(),
                        }
                    elif response.status_code==404:
                        st.warning("That batch is unavailable.")
                    else:
                        st.warning("Model performance analysis is temporarily unavailable.")

                saved_result=st.session_state.get("model_performance_result")
                if saved_result and saved_result["batch_id"]==selected_batch_id:
                    result=saved_result["data"]
                    performance=result["performance"]
                    dataset=performance["dataset"]
                    label_counts=dataset["label_counts"]

                    sdiv("DATASET FACTS")
                    c1,c2,c3=st.columns(3)
                    c1.metric("Total reviews",dataset["total_reviews"])
                    c2.metric("Reviews with sentiment",dataset["reviews_with_sentiment"])
                    c3.metric("Unlabeled reviews",label_counts["unlabeled"])

                    score_stats=dataset["score_stats"] or {}
                    score_cards=[
                        (name,stats)
                        for name,stats in score_stats.items()
                        if stats["count"]
                    ]
                    if score_cards:
                        score_columns=st.columns(len(score_cards))
                        for column,(name,stats) in zip(score_columns,score_cards):
                            column.metric(
                                f"Average {name}",
                                f'{stats["average"]:.4f}',
                                help=(
                                    f'{stats["count"]} values; range '
                                    f'{stats["minimum"]}–{stats["maximum"]}'
                                ),
                            )
                    st.caption(dataset["score_column_note"])

                    sdiv("STORED SENTIMENT LABELS")
                    if sum(label_counts.values()):
                        label_frame=pd.DataFrame(
                            [
                                {"Label":label.title(),"Reviews":count}
                                for label,count in label_counts.items()
                            ]
                        )
                        st.bar_chart(label_frame.set_index("Label"))
                    else:
                        st.info("No review labels are available for this dataset.")

                    evaluation=performance["evaluation"]
                    sdiv("LABELLED TEST-SET EVALUATION")
                    if evaluation is None:
                        st.info(performance["evaluation_status"])
                    else:
                        st.caption(performance["evaluation_status"])
                        ec1,ec2=st.columns(2)
                        ec1.metric("Labelled items",evaluation["labelled_count"])
                        ec2.metric("Accuracy",f'{evaluation["accuracy"]:.2%}')
                        st.markdown("**Per-class metrics**")
                        per_class_rows=[
                            {
                                "Label":item["label"].title(),
                                "Precision":item["precision"],
                                "Recall":item["recall"],
                                "F1":item["f1"],
                            }
                            for item in evaluation["per_class"]
                        ]
                        st.dataframe(pd.DataFrame(per_class_rows),use_container_width=True)
                        st.markdown("**Confusion matrix (actual rows, predicted columns)**")
                        confusion_frame=pd.DataFrame(
                            evaluation["confusion_matrix"]
                        ).reindex(
                            index=["positive","neutral","negative"],
                            columns=["positive","neutral","negative"],
                        )
                        st.dataframe(confusion_frame,use_container_width=True)

                    sdiv("AI PERFORMANCE SUMMARY")
                    if result["ai_summary"]:
                        st.markdown(result["ai_summary"])
                    if result["ai_error"]:
                        st.warning(result["ai_error"])
        except requests.RequestException:
            st.warning("Could not reach the Model Performance service. Please try again.")

# ── ROUTER ──
if not st.session_state['logged_in']:
    show_auth()
else:
    show_main()