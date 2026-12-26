from html import escape
import json
from pathlib import Path

import streamlit as st

from components.sidebar import NAV_GROUPS
from components.theme import get_theme_tokens


API_ROUTE_COUNT = 21  # Counted from FastAPI route decorators in backend/main.py.
BACKEND_TEST_COUNT = 79  # Verified with `python -m pytest --collect-only -q` in backend.
GALLERY_OPEN_CARD_KEY = "rs_gal_open_card"
GALLERY_FILTER_KEY = "rs_gal_filter"

CAPABILITIES = (
    {
        "title": "AI Dashboard",
        "slug": "ai-dashboard",
        "page": "Dashboard",
        "description": "Review totals, sentiment split, trends and top products for the active batch.",
        "tag": "Overview",
        "art": "dashboard",
        "facts": "The dashboard displays stored review counts, sentiment results, daily activity and product sentiment.",
    },
    {
        "title": "Sentiment Analysis",
        "slug": "sentiment-analysis",
        "page": "Single Analysis",
        "description": "TextBlob polarity and label for one review, saved to the database.",
        "tag": "Analysis",
        "art": "sentiment",
        "facts": "TextBlob polarity greater than 0.1 is Positive, less than -0.1 is Negative, and other values are Neutral. The review and sentiment result are saved.",
    },
    {
        "title": "Aspect-Based Sentiment Analysis",
        "slug": "aspect-based-sentiment-analysis",
        "page": "Aspect Analysis",
        "description": "Keyword matches for 7 aspects such as battery, build quality and delivery.",
        "tag": "Analysis",
        "art": "aspects",
        "facts": "Keyword-based. The frontend defines seven aspect keyword lists; matches are counted from review text.",
    },
    {
        "title": "Product Intelligence",
        "slug": "product-intelligence",
        "page": "Product Intelligence",
        "description": "Per-product sentiment and review-based scoring for an active batch.",
        "tag": "Intelligence",
        "art": "product",
        "facts": "With an active batch, product signals are calculated from stored reviews and sentiment results. Without one, the existing page displays a static demo leaderboard.",
    },
    {
        "title": "Review Analytics",
        "slug": "review-analytics",
        "page": "History",
        "description": "Saved single-review history, summary counts and CSV export.",
        "tag": "Reporting",
        "art": "analytics",
        "facts": "This page lists saved single-review records for the signed-in user and supports CSV export. Batch history is a separate page.",
    },
    {
        "title": "Customer Insights",
        "slug": "customer-insights",
        "page": "Voice of Customer",
        "description": "Customer needs, expectations and complaints grouped from review text.",
        "tag": "Intelligence",
        "art": "customer",
        "facts": "Voice of Customer groups themes from real review text and returns evidence excerpts.",
    },
    {
        "title": "AI Chatbot",
        "slug": "ai-chatbot",
        "page": "AI Chatbot",
        "description": "Ask questions about your reviews; answers come from the configured LLM and your data.",
        "tag": "Assistant",
        "art": "chatbot",
        "facts": "Answers come from the configured LLM and are limited to your stored data; BERT is a comparison label only and is not run.",
    },
    {
        "title": "Data Visualization",
        "slug": "data-visualization",
        "page": "BI Reports",
        "description": "Charts and business insight reports built from stored review numbers.",
        "tag": "Reporting",
        "art": "visualization",
        "facts": "BI reports aggregate stored review counts, sentiment and product data; the optional written summary uses the configured LLM.",
    },
)

GALLERY_FILTERS = (
    "All",
    "Overview",
    "Analysis",
    "Intelligence",
    "Reporting",
    "Assistant",
    "Sentiment",
    "Customer",
    "Visualization",
)

PIPELINE_STEPS = (
    (
        "Input",
        "Manual review text, a batch CSV, or reviews collected by the web scraper.",
    ),
    (
        "Language check",
        "The frontend uses langdetect and can use deep-translator when input is not English.",
    ),
    (
        "Sentiment",
        "TextBlob polarity: above 0.1 is Positive, below -0.1 is Negative, otherwise Neutral.",
    ),
    (
        "Storage",
        "FastAPI saves each Review and SentimentResult in the MySQL database.",
    ),
    (
        "Analytics",
        "Dashboard and BI Reports use stored results; Aspect Analysis counts keyword matches from seven frontend lists.",
    ),
    (
        "AI assistant",
        "The configured LLM receives up to 20 stored reviews and their sentiment data; the UI shows the number used when it is greater than zero.",
    ),
)

BUILT_WITH_GROUPS = (
    (
        "Backend",
        (
            ("FastAPI", "Serves the authenticated HTTP API."),
            ("uvicorn", "Runs the FastAPI application as an ASGI server."),
            ("SQLAlchemy", "Maps and queries stored users, batches, reviews and sentiment results."),
            ("PyMySQL", "Provides the MySQL driver selected by the SQLAlchemy database URL."),
            ("Pydantic", "Validates API request models."),
            ("PyJWT", "Signs and verifies bearer tokens."),
            ("bcrypt", "Hashes and checks user passwords."),
            ("requests", "Makes outbound HTTP requests for scraping and AI calls."),
            ("BeautifulSoup", "Parses HTML during supported-source scraping."),
        ),
    ),
    (
        "Engine",
        (("TextBlob", "The active sentiment engine; it supplies polarity and the sentiment label."),),
    ),
    (
        "AI answers",
        (
            (
                "OpenAI-compatible LLM API",
                "Configured through backend environment settings and called with requests; API errors are returned as errors.",
            ),
        ),
    ),
    (
        "Frontend",
        (
            ("Streamlit", "Renders the app, pages and widgets."),
            ("Plotly", "Renders interactive charts."),
            ("pandas", "Prepares review tables and chart data."),
            ("langdetect", "Detects the input language."),
            ("deep-translator", "Optionally translates non-English text."),
            ("FPDF", "Creates PDF exports."),
            ("requests", "Sends authenticated frontend requests to FastAPI."),
            ("Three.js 0.160.0", "Draws the optional 3D hero, loaded from a pinned CDN URL."),
        ),
    ),
)

ASSET_DIRECTORY = Path(__file__).resolve().parents[1] / "assets" / "gallery"

ARTWORK = {
    "dashboard": """
        <svg viewBox="0 0 360 180" aria-hidden="true">
          <rect x="42" y="26" width="276" height="128" rx="18" class="rs-gal-glass"/>
          <path d="M70 116h34V82H70zm55 0h34V60h-34zm55 0h34V94h-34zm55 0h34V45h-34z" class="rs-gal-bars"/>
          <path d="m73 68 48-15 45 12 60-28 54 12" class="rs-gal-line"/>
          <circle cx="280" cy="49" r="5" class="rs-gal-dot"/>
        </svg>
    """,
    "sentiment": """
        <svg viewBox="0 0 360 180" aria-hidden="true">
          <circle cx="180" cy="90" r="60" class="rs-gal-glass"/>
          <path d="M180 30a60 60 0 0 0 0 120z" class="rs-gal-positive"/>
          <path d="M180 30a60 60 0 0 1 52 90l-52-30z" class="rs-gal-neutral"/>
          <path d="M232 120a60 60 0 0 1-52 30V90z" class="rs-gal-negative"/>
          <circle cx="180" cy="90" r="29" class="rs-gal-hole"/>
        </svg>
    """,
    "aspects": """
        <svg viewBox="0 0 360 180" aria-hidden="true">
          <path d="m180 28 75 36-12 72-63 20-63-20-12-72z" class="rs-gal-outline"/>
          <path d="m180 51 49 24-8 45-41 13-39-15-7-43z" class="rs-gal-poly"/>
          <path d="M180 28v62m75-26-75 26m63 46-63-46m-63 46 63-46m-75-26 75 26" class="rs-gal-grid"/>
          <circle cx="180" cy="51" r="5" class="rs-gal-dot"/>
          <circle cx="229" cy="75" r="5" class="rs-gal-dot"/>
        </svg>
    """,
    "product": """
        <svg viewBox="0 0 360 180" aria-hidden="true">
          <path d="m180 25 72 37v57l-72 37-72-37V62z" class="rs-gal-glass"/>
          <path d="m108 62 72 38 72-38M180 100v56" class="rs-gal-line"/>
          <path d="m143 78 37 19 37-19" class="rs-gal-secondary"/>
          <circle cx="180" cy="62" r="8" class="rs-gal-dot"/>
        </svg>
    """,
    "analytics": """
        <svg viewBox="0 0 360 180" aria-hidden="true">
          <rect x="64" y="26" width="232" height="128" rx="16" class="rs-gal-glass"/>
          <path d="M92 54h80m-80 17h56m-56 54h145M92 137h93" class="rs-gal-grid"/>
          <path d="M215 79v33m18-48v48m18-22v22m18-61v61" class="rs-gal-bars"/>
          <path d="M92 92h52m-52 17h92" class="rs-gal-secondary"/>
        </svg>
    """,
    "customer": """
        <svg viewBox="0 0 360 180" aria-hidden="true">
          <path d="M66 45a15 15 0 0 1 15-15h132a15 15 0 0 1 15 15v54a15 15 0 0 1-15 15h-73l-35 25v-25H81a15 15 0 0 1-15-15z" class="rs-gal-glass"/>
          <path d="M103 62h87m-87 19h61" class="rs-gal-line"/>
          <path d="M177 104h94a14 14 0 0 1 14 14v25h-18v15l-23-15h-67a14 14 0 0 1-14-14z" class="rs-gal-secondary"/>
          <circle cx="246" cy="126" r="4" class="rs-gal-dot"/>
        </svg>
    """,
    "chatbot": """
        <svg viewBox="0 0 360 180" aria-hidden="true">
          <path d="M76 36h208a16 16 0 0 1 16 16v69a16 16 0 0 1-16 16h-33l-31 23v-23H76a16 16 0 0 1-16-16V52a16 16 0 0 1 16-16z" class="rs-gal-glass"/>
          <path d="M100 70h133m-133 25h105" class="rs-gal-line"/>
          <circle cx="253" cy="95" r="5" class="rs-gal-dot"/>
          <circle cx="270" cy="95" r="5" class="rs-gal-secondary"/>
        </svg>
    """,
    "visualization": """
        <svg viewBox="0 0 360 180" aria-hidden="true">
          <path d="M67 140h230M75 136V94h36v42zm57 0V59h36v77zm57 0V80h36v56zm57 0V39h36v97z" class="rs-gal-bars"/>
          <path d="m78 78 70-29 57 13 75-36" class="rs-gal-line"/>
          <circle cx="280" cy="26" r="5" class="rs-gal-dot"/>
        </svg>
    """,
}


def _gallery_css():
    card_selectors = ",\n".join(
        f".st-key-rs-gal-card-{card['slug']}" for card in CAPABILITIES
    )
    card_borders = ",\n".join(
        f".st-key-rs-gal-card-{card['slug']} [data-testid='stVerticalBlockBorderWrapper']"
        for card in CAPABILITIES
    )
    return f"""
    <style>
      .rs-gal-hero-caption {{ margin-top: .35rem; }}
      .st-key-rs-gal-hero iframe {{
        width: 100% !important;
        height: 460px !important;
        border: 0 !important;
        border-radius: 20px !important;
      }}
      .rs-gal-section-title {{ margin: 1.4rem 0 .75rem; }}
      .rs-gal-timeline {{
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: .8rem;
      }}
      .rs-gal-step {{
        position: relative;
        min-height: 142px;
        padding: 1rem;
        border: 1px solid var(--rs-border);
        border-radius: 14px;
        background: var(--rs-card);
        color: var(--rs-text);
      }}
      .rs-gal-step-number {{
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 1.8rem;
        height: 1.8rem;
        margin-bottom: .65rem;
        border: 1px solid var(--rs-border);
        border-radius: 50%;
        color: var(--rs-violet);
        background: var(--rs-subtle);
        font-size: .78rem;
        font-weight: 700;
      }}
      .rs-gal-step h3 {{ margin: 0 0 .4rem; font-size: 1rem; }}
      .rs-gal-step p {{ margin: 0; color: var(--rs-muted); font-size: .88rem; }}
      .rs-gal-card-tag {{
        display: inline-block;
        padding: .2rem .6rem;
        border: 1px solid var(--rs-border);
        border-radius: 999px;
        color: var(--rs-violet);
        background: var(--rs-subtle);
        font-size: .75rem;
        font-weight: 700;
      }}
      .rs-gal-card-title {{ margin: .7rem 0 .35rem; font-size: 1.12rem; }}
      .rs-gal-card-copy {{ min-height: 3.2rem; color: var(--rs-muted); }}
      .rs-gal-page-name {{ color: var(--rs-muted); font-size: .8rem; }}
      .rs-gal-art {{
        display: flex;
        align-items: center;
        justify-content: center;
        min-height: 148px;
        margin-bottom: .75rem;
        overflow: hidden;
        border: 1px solid var(--rs-border);
        border-radius: 13px;
        background:
          radial-gradient(ellipse at 50% 0%, var(--rs-subtle), var(--rs-card) 72%),
          var(--rs-card);
      }}
      .rs-gal-art svg {{ display: block; width: 100%; max-width: 360px; height: 100%; }}
      .rs-gal-art--dashboard, .rs-gal-art--analytics {{ min-height: 172px; }}
      .rs-gal-art--aspects, .rs-gal-art--visualization {{ min-height: 158px; }}
      .rs-gal-art--product, .rs-gal-art--customer {{ min-height: 142px; }}
      .rs-gal-art--chatbot {{ min-height: 132px; }}
      .rs-gal-art-detail {{ min-height: 230px; }}
      .rs-gal-glass {{ fill: var(--rs-subtle); stroke: var(--rs-border); stroke-width: 2; }}
      .rs-gal-hole {{ fill: var(--rs-card); }}
      .rs-gal-bars {{ fill: var(--rs-violet); opacity: .84; }}
      .rs-gal-positive {{ fill: var(--rs-positive); opacity: .9; }}
      .rs-gal-neutral {{ fill: var(--rs-neutral); opacity: .9; }}
      .rs-gal-negative {{ fill: var(--rs-negative); opacity: .9; }}
      .rs-gal-line {{ fill: none; stroke: var(--rs-teal); stroke-width: 4; stroke-linecap: round; stroke-linejoin: round; }}
      .rs-gal-secondary {{ fill: var(--rs-blue); opacity: .8; }}
      .rs-gal-poly {{ fill: var(--rs-violet); fill-opacity: .34; stroke: var(--rs-teal); stroke-width: 2; }}
      .rs-gal-outline {{ fill: var(--rs-subtle); fill-opacity: .36; stroke: var(--rs-border); stroke-width: 2; }}
      .rs-gal-grid {{ fill: none; stroke: var(--rs-border); stroke-width: 1.5; }}
      .rs-gal-dot {{ fill: var(--rs-teal); }}
      {card_selectors} {{
        transform-origin: center center;
        transition: transform .2s ease, filter .2s ease;
      }}
      {card_selectors}:hover {{
        z-index: 2;
        transform: perspective(1100px) rotateX(.6deg) rotateY(-.7deg) translateY(-4px);
      }}
      {card_borders} {{
        overflow: hidden;
        border-color: var(--rs-border) !important;
        border-radius: 17px !important;
        background: var(--rs-card) !important;
        box-shadow: var(--rs-shadow);
      }}
      {card_selectors}:hover [data-testid='stVerticalBlockBorderWrapper'] {{
        box-shadow: var(--rs-shadow-strong);
      }}
      .rs-gal-stack-grid {{
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: .75rem;
      }}
      .rs-gal-stack-group {{
        padding: 1rem;
        border: 1px solid var(--rs-border);
        border-radius: 14px;
        background: var(--rs-card);
      }}
      .rs-gal-stack-group h3 {{ margin: 0 0 .65rem; font-size: 1rem; }}
      .rs-gal-stack-item {{
        display: inline-flex;
        flex-direction: column;
        gap: .15rem;
        margin: 0 .4rem .45rem 0;
        padding: .4rem .55rem;
        border: 1px solid var(--rs-border);
        border-radius: 9px;
        background: var(--rs-subtle);
        vertical-align: top;
      }}
      .rs-gal-stack-item strong {{ color: var(--rs-text); font-size: .78rem; }}
      .rs-gal-stack-item small {{ color: var(--rs-muted); font-size: .7rem; }}
      .rs-gal-stack-note {{ color: var(--rs-muted); font-size: .86rem; }}
      @media (max-width: 760px) {{
        .rs-gal-timeline {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
        .rs-gal-stack-grid {{ grid-template-columns: 1fr; }}
      }}
      @media (max-width: 600px) {{
        .st-key-rs-gal-hero iframe {{ height: 380px !important; }}
        .rs-gal-timeline {{ grid-template-columns: 1fr; }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        {card_selectors} {{
          transition: none !important;
          animation: none !important;
          transform: none !important;
          filter: none !important;
        }}
        {card_selectors}:hover {{ transform: none !important; filter: none !important; }}
        {card_selectors}:hover [data-testid='stVerticalBlockBorderWrapper'] {{
          box-shadow: var(--rs-shadow) !important;
        }}
      }}
    </style>
    """


def _hero_html(theme):
    tokens = get_theme_tokens(theme)
    hero_html = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>
    * { box-sizing: border-box; }
    html, body { width: 100%; height: 100%; margin: 0; overflow: hidden; }
    :root {
      --rs-gal-background: __BACKGROUND_CSS__;
      --rs-gal-card: __CARD_CSS__;
      --rs-gal-border: __BORDER_CSS__;
      --rs-gal-text: __TEXT_CSS__;
      --rs-gal-muted: __MUTED_CSS__;
      --rs-gal-primary: __PRIMARY_CSS__;
      --rs-gal-blue: __BLUE_CSS__;
      --rs-gal-teal: __TEAL_CSS__;
      --rs-gal-violet: __VIOLET_CSS__;
      --rs-gal-subtle: __SUBTLE_CSS__;
      --rs-gal-shadow-strong: __SHADOW_STRONG_CSS__;
    }
    body {
      background: var(--rs-gal-background);
      color: var(--rs-gal-text);
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }
    .rs-gal-hero {
      position: relative;
      display: flex;
      align-items: center;
      min-height: 460px;
      height: 100%;
      overflow: hidden;
      padding: clamp(28px, 6vw, 76px);
      border: 1px solid var(--rs-gal-border);
      border-radius: 20px;
      background:
        radial-gradient(ellipse at 82% 48%, color-mix(in srgb, var(--rs-gal-teal) 11%, var(--rs-gal-background)), var(--rs-gal-background) 36%),
        radial-gradient(ellipse at 69% 28%, color-mix(in srgb, var(--rs-gal-violet) 16%, var(--rs-gal-background)), var(--rs-gal-background) 44%),
        linear-gradient(135deg, var(--rs-gal-background) 0%, var(--rs-gal-card) 58%, var(--rs-gal-background) 100%);
    }
    .rs-gal-copy { position: relative; z-index: 2; max-width: 620px; }
    .rs-gal-eyebrow {
      display: inline-block;
      margin-bottom: 1rem;
      padding: .38rem .7rem;
      border: 1px solid color-mix(in srgb, var(--rs-gal-violet) 55%, var(--rs-gal-border));
      border-radius: 999px;
      color: var(--rs-gal-blue);
      background: color-mix(in srgb, var(--rs-gal-card) 80%, var(--rs-gal-background));
      font-size: .78rem;
      font-weight: 700;
      letter-spacing: .08em;
      text-transform: uppercase;
    }
    h1 {
      max-width: 580px;
      margin: 0;
      font-size: clamp(2.25rem, 5.7vw, 4.5rem);
      line-height: 1.04;
      letter-spacing: -.045em;
    }
    .rs-gal-lead { margin: 1.1rem 0 0; color: var(--rs-gal-muted); font-size: clamp(1rem, 1.7vw, 1.2rem); }
    .rs-gal-subline { margin: .8rem 0 0; color: var(--rs-gal-muted); font-size: .92rem; }
    .rs-gal-orb-fallback {
      position: absolute;
      right: 7%;
      top: 50%;
      width: min(36vw, 310px);
      min-width: 190px;
      aspect-ratio: 1;
      border: 1px solid color-mix(in srgb, var(--rs-gal-teal) 35%, var(--rs-gal-border));
      border-radius: 50%;
      background:
        radial-gradient(circle at 34% 28%, color-mix(in srgb, var(--rs-gal-teal) 82%, var(--rs-gal-card)), var(--rs-gal-background) 17%),
        radial-gradient(circle at 42% 38%, var(--rs-gal-violet) 0%, var(--rs-gal-card) 46%, var(--rs-gal-background) 72%);
      box-shadow: var(--rs-gal-shadow-strong), inset -18px -16px 36px color-mix(in srgb, var(--rs-gal-background) 86%, var(--rs-gal-card));
      transform: translateY(-50%);
      animation: rs-gal-orb-float 7s ease-in-out infinite;
      transition: opacity .3s ease;
    }
    .rs-gal-orb-fallback::before, .rs-gal-orb-fallback::after {
      position: absolute;
      inset: -11%;
      border: 1px solid color-mix(in srgb, var(--rs-gal-teal) 22%, var(--rs-gal-border));
      border-radius: 50%;
      content: "";
      transform: rotateX(68deg) rotateZ(-18deg);
    }
    .rs-gal-orb-fallback::after {
      inset: -20% 3%;
      border-color: color-mix(in srgb, var(--rs-gal-violet) 38%, var(--rs-gal-border));
      transform: rotateX(68deg) rotateZ(38deg);
    }
    #rs-gal-canvas {
      position: absolute;
      z-index: 1;
      right: 5%;
      top: 50%;
      width: min(42vw, 370px);
      height: min(42vw, 370px);
      opacity: 0;
      transform: translateY(-50%);
      transition: opacity .4s ease;
    }
    .rs-gal-webgl-ready #rs-gal-canvas { opacity: 1; }
    .rs-gal-webgl-ready .rs-gal-orb-fallback { opacity: 0; }
    @keyframes rs-gal-orb-float {
      0%, 100% { margin-top: 0; }
      50% { margin-top: -8px; }
    }
    @media (max-width: 700px) {
      .rs-gal-hero { min-height: 380px; padding: 26px; align-items: flex-start; }
      .rs-gal-copy { max-width: 100%; padding-top: 15px; }
      h1 { max-width: 430px; font-size: clamp(2rem, 9vw, 3rem); }
      .rs-gal-lead { max-width: 440px; font-size: .98rem; }
      .rs-gal-subline { font-size: .82rem; }
      .rs-gal-orb-fallback { right: -38px; top: auto; bottom: -106px; width: 205px; min-width: 205px; transform: none; }
      #rs-gal-canvas { right: -28px; top: auto; bottom: -98px; width: 225px; height: 225px; transform: none; }
    }
    @media (prefers-reduced-motion: reduce) {
      .rs-gal-orb-fallback, #rs-gal-canvas { animation: none !important; transition: none !important; }
    }
  </style>
</head>
<body>
  <main class="rs-gal-hero" id="rs-gal-hero">
    <div class="rs-gal-orb-fallback" aria-hidden="true"></div>
    <canvas id="rs-gal-canvas" aria-hidden="true"></canvas>
    <div class="rs-gal-copy">
      <div class="rs-gal-eyebrow">ReviewSense AI</div>
      <h1>Customer review intelligence</h1>
      <p class="rs-gal-lead">Sentiment, aspects and AI answers from your real reviews.</p>
      <p class="rs-gal-subline">8 AI modules · one Streamlit app</p>
    </div>
  </main>
  <script>
    (() => {
      const hero = document.getElementById("rs-gal-hero");
      const canvas = document.getElementById("rs-gal-canvas");
      if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

      const script = document.createElement("script");
      script.src = "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.min.js";
      script.async = true;
      let settled = false;
      const timeout = window.setTimeout(() => {
        settled = true;
        script.remove();
      }, 4000);
      script.onerror = () => {
        settled = true;
        window.clearTimeout(timeout);
      };
      script.onload = () => {
        if (settled || !window.THREE) return;
        window.clearTimeout(timeout);
        try {
          const THREE = window.THREE;
          const renderer = new THREE.WebGLRenderer({
            canvas,
            alpha: true,
            antialias: true,
          });
          renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
          renderer.setClearColor(__BACKGROUND_JS__, 0);

          const scene = new THREE.Scene();
          const camera = new THREE.PerspectiveCamera(38, 1, 0.1, 100);
          camera.position.z = 4.8;
          const sphere = new THREE.Mesh(
            new THREE.SphereGeometry(1.12, 40, 32),
            new THREE.MeshStandardMaterial({
              color: __PRIMARY_JS__,
              emissive: __PRIMARY_JS__,
              emissiveIntensity: 0.24,
              metalness: 0.38,
              roughness: 0.28,
            })
          );
          scene.add(sphere);
          const wireSphere = new THREE.Mesh(
            new THREE.SphereGeometry(1.16, 18, 12),
            new THREE.MeshBasicMaterial({
              color: __BLUE_JS__,
              wireframe: true,
              transparent: true,
              opacity: 0.2,
            })
          );
          scene.add(wireSphere);
          scene.add(new THREE.AmbientLight(__TEXT_JS__, 1.45));
          const light = new THREE.PointLight(__BLUE_JS__, 34, 12);
          light.position.set(2.4, 1.8, 3.2);
          scene.add(light);

          const positions = new Float32Array(180 * 3);
          for (let i = 0; i < positions.length; i += 3) {
            positions[i] = (Math.random() - 0.5) * 4.2;
            positions[i + 1] = (Math.random() - 0.5) * 4.2;
            positions[i + 2] = (Math.random() - 0.5) * 2.2;
          }
          const particleGeometry = new THREE.BufferGeometry();
          particleGeometry.setAttribute(
            "position",
            new THREE.BufferAttribute(positions, 3)
          );
          const particles = new THREE.Points(
            particleGeometry,
            new THREE.PointsMaterial({
              color: __BLUE_JS__,
              size: 0.025,
              transparent: true,
              opacity: 0.72,
            })
          );
          scene.add(particles);

          const resize = () => {
            const bounds = hero.getBoundingClientRect();
            const size = Math.min(bounds.width * 0.42, 370);
            renderer.setSize(size, size, false);
            camera.aspect = 1;
            camera.updateProjectionMatrix();
          };
          resize();
          renderer.render(scene, camera);
          hero.classList.add("rs-gal-webgl-ready");

          let frame = 0;
          const animate = () => {
            frame = 0;
            if (document.hidden) return;
            sphere.rotation.y += 0.003;
            sphere.rotation.x += 0.001;
            wireSphere.rotation.y -= 0.002;
            particles.rotation.y += 0.0007;
            renderer.render(scene, camera);
            frame = window.requestAnimationFrame(animate);
          };
          const start = () => {
            if (!document.hidden && frame === 0) {
              frame = window.requestAnimationFrame(animate);
            }
          };
          document.addEventListener("visibilitychange", () => {
            if (document.hidden && frame !== 0) {
              window.cancelAnimationFrame(frame);
              frame = 0;
            } else {
              start();
            }
          });
          window.addEventListener("resize", resize);
          start();
        } catch (_) {
          settled = true;
        }
      };
      document.head.appendChild(script);
    })();
  </script>
</body>
</html>"""
    replacements = {
        "__BACKGROUND_CSS__": tokens["background"],
        "__CARD_CSS__": tokens["card"],
        "__BORDER_CSS__": tokens["border"],
        "__TEXT_CSS__": tokens["text"],
        "__MUTED_CSS__": tokens["muted"],
        "__PRIMARY_CSS__": tokens["primary"],
        "__BLUE_CSS__": tokens["blue"],
        "__TEAL_CSS__": tokens["teal"],
        "__VIOLET_CSS__": tokens["violet"],
        "__SUBTLE_CSS__": tokens["subtle"],
        "__SHADOW_STRONG_CSS__": tokens["shadow_strong"],
        "__BACKGROUND_JS__": json.dumps(tokens["background"]),
        "__PRIMARY_JS__": json.dumps(tokens["primary"]),
        "__BLUE_JS__": json.dumps(tokens["blue"]),
        "__TEXT_JS__": json.dumps(tokens["text"]),
    }
    for placeholder, value in replacements.items():
        hero_html = hero_html.replace(placeholder, value)
    return hero_html


def _asset_path(card):
    image = ASSET_DIRECTORY / f"{card['slug']}.png"
    return image if image.is_file() else None


def _render_art(card, detail=False):
    asset = _asset_path(card)
    if asset is not None:
        st.image(str(asset), width="stretch")
        return
    class_name = f"rs-gal-art rs-gal-art--{card['art']}"
    if detail:
        class_name += " rs-gal-art-detail"
    st.markdown(
        f'<div class="{class_name}">{ARTWORK[card["art"]]}</div>',
        unsafe_allow_html=True,
    )


def _open_page(page):
    st.session_state["active_menu"] = page
    st.session_state[GALLERY_OPEN_CARD_KEY] = None
    st.rerun()


def _dismiss_gallery_details():
    st.session_state[GALLERY_OPEN_CARD_KEY] = None


@st.dialog(
    "Gallery capability details",
    width="large",
    on_dismiss=_dismiss_gallery_details,
)
def _show_gallery_details(visible_cards):
    open_slug = st.session_state.get(GALLERY_OPEN_CARD_KEY)
    card_index = next(
        (index for index, card in enumerate(visible_cards) if card["slug"] == open_slug),
        None,
    )
    if card_index is None:
        return

    card = visible_cards[card_index]
    _render_art(card, detail=True)
    st.markdown(
        f'<span class="rs-gal-card-tag">{escape(card["tag"])}</span>',
        unsafe_allow_html=True,
    )
    st.markdown(f"## {card['title']}")
    st.write(card["description"])
    st.markdown(f'<div class="rs-gal-page-name">Real page: {escape(card["page"])}</div>',
                unsafe_allow_html=True)
    st.info(card["facts"])

    previous_column, next_column = st.columns(2, gap="small")
    with previous_column:
        if st.button("Previous", key="rs_gal_detail_previous", width="stretch"):
            st.session_state[GALLERY_OPEN_CARD_KEY] = visible_cards[
                (card_index - 1) % len(visible_cards)
            ]["slug"]
    with next_column:
        if st.button("Next", key="rs_gal_detail_next", width="stretch"):
            st.session_state[GALLERY_OPEN_CARD_KEY] = visible_cards[
                (card_index + 1) % len(visible_cards)
            ]["slug"]

    if st.button(
        "Open page",
        key=f"rs_gal_detail_open_{card['slug']}",
        type="primary",
        width="stretch",
    ):
        _open_page(card["page"])


def _render_card(card, column):
    with column:
        with st.container(key=f"rs-gal-card-{card['slug']}", border=True):
            _render_art(card)
            st.markdown(
                f'<span class="rs-gal-card-tag">{escape(card["tag"])}</span>',
                unsafe_allow_html=True,
            )
            st.markdown(
                f'<h3 class="rs-gal-card-title">{escape(card["title"])}</h3>',
                unsafe_allow_html=True,
            )
            st.markdown(
                f'<div class="rs-gal-card-copy">{escape(card["description"])}</div>',
                unsafe_allow_html=True,
            )
            st.markdown(
                f'<div class="rs-gal-page-name">Real page: {escape(card["page"])}</div>',
                unsafe_allow_html=True,
            )
            detail_column, open_column = st.columns(2, gap="small")
            with detail_column:
                if st.button(
                    "View details",
                    key=f"rs_gal_details_{card['slug']}",
                    width="stretch",
                ):
                    st.session_state[GALLERY_OPEN_CARD_KEY] = card["slug"]
                    st.rerun()
            with open_column:
                if st.button(
                    "Open page",
                    key=f"rs_gal_open_page_{card['slug']}",
                    type="primary",
                    width="stretch",
                ):
                    _open_page(card["page"])


def _render_pipeline():
    steps = []
    for index, (title, description) in enumerate(PIPELINE_STEPS, start=1):
        steps.append(
            '<article class="rs-gal-step">'
            f'<span class="rs-gal-step-number">{index:02d}</span>'
            f"<h3>{escape(title)}</h3>"
            f"<p>{escape(description)}</p>"
            "</article>"
        )
    st.markdown(
        '<div class="rs-gal-timeline">' + "".join(steps) + "</div>",
        unsafe_allow_html=True,
    )


def _render_built_with():
    groups = []
    for title, libraries in BUILT_WITH_GROUPS:
        items = "".join(
            '<span class="rs-gal-stack-item">'
            f"<strong>{escape(name)}</strong>"
            f"<small>{escape(role)}</small>"
            "</span>"
            for name, role in libraries
        )
        groups.append(
            '<section class="rs-gal-stack-group">'
            f"<h3>{escape(title)}</h3>{items}</section>"
        )
    st.markdown(
        '<div class="rs-gal-stack-grid">' + "".join(groups) + "</div>",
        unsafe_allow_html=True,
    )
    st.caption("BERT appears only as a comparison label in the app. It is not loaded or run.")


def render_gallery(theme="light"):
    st.markdown(_gallery_css(), unsafe_allow_html=True)

    with st.container(key="rs-gal-hero"):
        st.iframe(_hero_html(theme), width="stretch", height=460)
    st.caption(
        "3D view needs WebGL and the CDN. Without them the page shows the static orb."
    )

    st.markdown('<h2 class="rs-gal-section-title">Verified project counts</h2>',
                unsafe_allow_html=True)
    page_count = sum(len(pages) for _, pages in NAV_GROUPS) - 1
    stat_values = (
        ("AI modules", len(CAPABILITIES)),
        ("Pages", page_count),
        ("API routes", API_ROUTE_COUNT),
        ("Backend tests", BACKEND_TEST_COUNT),
    )
    stat_columns = st.columns(4, gap="medium")
    for column, (label, value) in zip(stat_columns, stat_values):
        column.metric(label, value)

    st.markdown('<h2 class="rs-gal-section-title">Review-to-insight pipeline</h2>',
                unsafe_allow_html=True)
    _render_pipeline()

    st.markdown('<h2 class="rs-gal-section-title">Explore capabilities</h2>',
                unsafe_allow_html=True)
    st.selectbox(
        "Category",
        GALLERY_FILTERS,
        key=GALLERY_FILTER_KEY,
    )
    selected_filter = st.session_state.get(GALLERY_FILTER_KEY, "All")
    if selected_filter == "All":
        visible_cards = list(CAPABILITIES)
    else:
        needle = selected_filter.casefold()
        visible_cards = [
            card
            for card in CAPABILITIES
            if needle in card["title"].casefold() or needle in card["tag"].casefold()
        ]
    st.caption(f"Showing {len(visible_cards)} of {len(CAPABILITIES)}")

    columns = st.columns(3, gap="medium")
    for index, card in enumerate(visible_cards):
        _render_card(card, columns[index % len(columns)])

    st.markdown('<h2 class="rs-gal-section-title">Built with</h2>',
                unsafe_allow_html=True)
    _render_built_with()

    open_slug = st.session_state.get(GALLERY_OPEN_CARD_KEY)
    if open_slug is not None:
        if any(card["slug"] == open_slug for card in visible_cards):
            _show_gallery_details(visible_cards)
        else:
            st.session_state[GALLERY_OPEN_CARD_KEY] = None
