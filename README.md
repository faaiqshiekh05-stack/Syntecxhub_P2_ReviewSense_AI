<div align="center">

# 🧠 ReviewSense AI

### Advanced Ecommerce Sentiment Intelligence Platform

[![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.x-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io)
[![MySQL](https://img.shields.io/badge/MySQL-8.0-4479A1?style=for-the-badge&logo=mysql&logoColor=white)](https://mysql.com)
[![TextBlob](https://img.shields.io/badge/TextBlob-NLP-8A2BE2?style=for-the-badge)](https://textblob.readthedocs.io)

_Analyze customer reviews in real-time, scrape ecommerce platforms, detect product risks, and generate actionable market intelligence — all in one platform._

![ReviewSense AI Dashboard](https://img.shields.io/badge/Status-Active-10b981?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-a78bfa?style=for-the-badge)

</div>

---

## 📌 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Current Gallery and implementation facts](#-current-gallery-and-implementation-facts)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Installation](#-installation)
- [Running the App](#-running-the-app)
- [Environment Variables](#-environment-variables)
- [API Endpoints](#-api-endpoints)
- [Screenshots](#-screenshots)
- [Author](#-author)

---

## 🚀 Overview

**ReviewSense AI** is a full-stack ecommerce review analytics platform. TextBlob computes sentiment polarity and labels; optional configured-LLM features provide chat and written summaries. It allows businesses and analysts to:

- Analyze customer reviews with TextBlob sentiment polarity and labels
- Scrape reviews directly from Daraz, Amazon, AliExpress and more
- Detect product risks and automatically flag underperforming products
- Generate product leaderboards with scoring and trend analysis
- Export ban reports and history to PDF and CSV

The app uses a FastAPI backend and a Streamlit frontend.

---

## ✨ Features

| Feature | Description |
| --- | --- |
| 🔎 **Single Analysis** | Analyze one review with the real TextBlob sentiment verdict, polarity and confidence |
| 📂 **Batch Processing** | Upload a CSV and analyze many reviews at once |
| 🌐 **Web Scraper** | Scrape and analyze reviews from supported ecommerce pages |
| 📊 **Aspect Analysis** | Compare keyword matches across seven product dimensions; this is keyword-based, not an aspect-learning model |
| 📈 **Product Intelligence** | Show product scoring, ratings, trends and sentiment mix |
| 🗣️ **Voice of Customer** | Summarize themes and real review excerpts from stored reviews |
| 🔎 **Product Quality Inspector** | Identify defect terms and low-sample product findings from stored evidence |
| 🧭 **Customer Journey** | Map keyword-defined stages and sentiment patterns from stored reviews |
| 💡 **Innovation Suggestions** | Generate evidence-backed feature ideas through the configured LLM |
| 🕵️ **AI Review Detective** | Find matching reviews with `#review_id` evidence and request AI causes cited to real returned review IDs |
| 🚫 **Risk Management** | Flag products below a configurable sentiment threshold |
| 📋 **Batch History** | Browse, load and delete the signed-in user's batches |
| 📜 **Audit History** | Browse history and clear single or complete user data |
| 📊 **BI Reports** | Generate stored-data summaries and optional AI report text |
| 🧪 **Model Performance** | Compare stored TextBlob, BERT and GPT-4 labels where available |
| 🌐 **Multi-Language** | Detect and optionally translate non-English review text |
| 📥 **PDF Export** | Generate a ban-report PDF for the selected batch |
| 🔐 **Authentication** | JWT login and per-user data isolation |
| 🎙️ **Voice Intelligence Assistant** | Browser speech input fills the existing assistant draft; browser speech synthesis reads real assistant answers aloud |
| 💬 **Floating Assistant** | Shared chat panel with five quick prompts and a `Ready` status |
| ⚙️ **Settings** | Configurable ban threshold and translation toggle |
| 🪩 **Gallery** | Default first page after sign-in, with eight capability cards and a Three.js fallback hero |

---

## 🪩 Current Gallery and implementation facts

### Navigation and appearance

- **Gallery** is the first sidebar page and the default page after sign-in. The sidebar contains **20 pages** in this order:
  1. **OVERVIEW:** Gallery, Dashboard
  2. **ANALYSIS:** Single Analysis, Batch Processing, Web Scraper
  3. **INTELLIGENCE:** Aspect Analysis, Product Intelligence, Voice of Customer, Product Quality Inspector, Customer Journey, Innovation Suggestions, Review Detective
  4. **REPORTING:** Batch History, History, BI Reports, Model Performance
  5. **MANAGEMENT:** Ban Products, Dataset Intelligence, Settings
  6. **AI ASSISTANT:** AI Chatbot
- Gallery remains the default page after sign-in.
- The app supports **Light, Dark and System** themes. Theme colors come from `frontend/components/theme.py`, and the existing UI tokens are shared by Light and Dark modes. Native Streamlit widgets such as tables, dropdown lists and the file uploader may retain light-looking internals in Dark mode.
- The Gallery presents **8 capability modules**.
- The Gallery hero attempts to load Three.js from `cdn.jsdelivr.net` and render a WebGL scene. A static orb remains as the fallback when WebGL or the CDN is unavailable.
- The floating assistant uses a glass-style panel, five quick prompts, and a **Ready** status. Browser speech input and speech synthesis are optional and depend on browser support. Recognition fills the normal draft and never sends it automatically.
- AI Review Detective searches matching stored evidence and asks the configured LLM for causes. Every displayed cause must cite review IDs that came back from the evidence search.

### Verified counts

| Measure | Verified value |
| ------- | -------------- |
| Gallery capability modules | 8 |
| Sidebar pages | 20 |
| FastAPI route decorators in `backend/main.py` | 23 |
| Backend tests passing | 90 |

The page and route counts and test count were verified against the current workspace.

### Review-to-insight pipeline and limitations

1. **Input:** a single review, an uploaded batch, or reviews from a supported scraper source.
2. **Language handling:** Single Analysis detects the input language and can translate non-English text before submitting it.
3. **Sentiment:** TextBlob polarity is Positive above `0.1`, Negative below `-0.1`, and Neutral otherwise.
4. **Storage:** the backend stores reviews and their `SentimentResult` records.
5. **Analytics:** dashboard and report values are derived from stored review data. Aspect Analysis counts matches against seven keyword lists; it is not a learned aspect model.
6. **Assistant:** when configured, the backend LLM answers questions using the signed-in user's stored review data. Voice input uses browser speech recognition and voice output uses browser speech synthesis; no audio is sent to the backend.
7. **Review Detective:** product matching is exact and case-insensitive, topic matching uses topic keywords, and the evidence response is limited to the signed-in user's reviews.

TextBlob is the only real sentiment engine currently run by the app. BERT and GPT-4 appear as model labels and comparison options only; they are not separate running sentiment engines. Customer Journey stages and aspect dimensions use keyword matching. Demo cards can appear on pages when no batch is loaded. AI features that require `LLM_API_KEY` return the honest `503` response `AI is not configured` instead of inventing an answer. Review Detective also requires internet access for the configured LLM call. The 3D hero requires browser WebGL and CDN access; otherwise the static orb is shown.

### Future work (not built)

- AI Debate Room
- Assistant persona orb
- Avatar Presenter
- Review Galaxy

---

## 🛠 Tech Stack

### Backend

| Technology          | Purpose                 |
| ------------------- | ----------------------- |
| **FastAPI**         | REST API framework      |
| **MySQL**           | Production database     |
| **SQLAlchemy**      | ORM for database models |
| **TextBlob**        | NLP sentiment analysis  |
| **BeautifulSoup4**  | Web scraping            |
| **Uvicorn**         | ASGI server             |
| **fpdf2**           | PDF generation          |
| **LangDetect**      | Language detection      |
| **Deep Translator** | Auto-translation        |

### Frontend

| Technology    | Purpose                   |
| ------------- | ------------------------- |
| **Streamlit** | Interactive web UI        |
| **Plotly**    | Charts and visualizations |
| **Pandas**    | Data manipulation         |

---

## 📁 Project Structure

```
sentimental_analyzer_app/
│
├── backend/                        # FastAPI REST API
│   ├── main.py                     # All API routes & business logic
│   ├── auth.py                     # Authentication helpers
│   ├── models.py                   # SQLAlchemy database models
│   ├── database.py                 # DB connection & session setup
│   ├── scraper.py                  # Ecommerce review scraper
│   ├── migrate_data.py             # Database migration scripts
│   ├── requirements.txt            # Backend Python dependencies
│   └── .env.example                # Environment variable template
│
├── frontend/                       # Streamlit UI
│   ├── app.py                      # Main frontend application
│   ├── requirements.txt            # Frontend Python dependencies
│   └── .streamlit/
│       └── config.toml             # Streamlit theme config
│
├── database/                       # SQL schema & queries
│   ├── schema.sql                  # Database table definitions
│   ├── queries.sql                 # Useful SQL queries
│   └── reviews.sql                 # Review table structure
│
├── .gitignore                      # Files excluded from Git
└── README.md                       # This file
```

---

## ⚙️ Installation

### Prerequisites

- Python 3.11+
- MySQL 8.0+
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/mamoonxeikh-byte/ReviewSense-AI.git
cd ReviewSense-AI
```

### 2. Setup Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

# Install dependencies
pip install -r requirements.txt
```

### 3. Setup Frontend

```bash
cd frontend

# Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

# Install dependencies
pip install -r requirements.txt
```

### 4. Configure Environment Variables

```bash
cd backend
cp .env.example .env
# Edit .env and fill in your MySQL credentials
```

### 5. Setup Database

```bash
# Import the schema into your MySQL
mysql -u root -p your_database < database/schema.sql
```

---

## 🚀 Running the App

You need **two terminals** running simultaneously:

**Terminal 1 — Start Backend (FastAPI)**

```bash
cd backend
venv\Scripts\activate
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

**Terminal 2 — Start Frontend (Streamlit)**

```bash
cd frontend
venv\Scripts\activate
streamlit run app.py
```

Then open your browser at:

```
http://localhost:8501
```

> ⚠️ **Important:** Start the backend first before opening the frontend, otherwise you will get connection errors on the login page.

---

## 🔐 Environment Variables

Create a `.env` file inside the `backend/` folder based on `.env.example`:

```env
DB_HOST=localhost
DB_PORT=3306
DB_NAME=sentimental_analyzer
DB_USER=root
DB_PASSWORD=your_mysql_password
SECRET_KEY=your_secret_key_here
ACCESS_TOKEN_EXPIRE_MINUTES=60
LLM_API_KEY=your_llm_api_key_here
```

> Never commit your real `.env` file to GitHub. It is already listed in `.gitignore`. `LLM_API_KEY` is optional: features that use the configured LLM report not-configured or temporarily-unavailable states when it is absent or the provider cannot be reached.

---

## 📡 API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| `POST` | `/register` | Create a user account |
| `POST` | `/login` | Authenticate and return a JWT |
| `GET` | `/dashboard/metrics` | Read dashboard metrics for the signed-in user |
| `GET` | `/dashboard/product-sentiment` | Read product sentiment for the signed-in user |
| `POST` | `/analyze` | Analyze one review |
| `POST` | `/batch` | Analyze an uploaded review batch |
| `GET` | `/batches` | List the signed-in user's batches |
| `GET` | `/batches/{batch_id}/reviews` | Read one owned batch and its reviews |
| `DELETE` | `/batches/{batch_id}` | Delete one owned batch |
| `GET` | `/history` | Read user history |
| `DELETE` | `/history/clear` | Clear the signed-in user's history |
| `DELETE` | `/history/singles` | Clear the signed-in user's single reviews |
| `GET` | `/dataset-intelligence` | Analyze dataset quality |
| `GET` | `/reports/summary` | Generate a BI report |
| `GET` | `/voice-of-customer` | Summarize voice-of-customer themes |
| `GET` | `/product-quality` | Inspect product quality evidence |
| `GET` | `/customer-journey` | Analyze keyword-defined journey stages |
| `GET` | `/innovation-suggestions` | Generate innovation suggestions |
| `GET` | `/model-performance` | Read model-performance metrics |
| `POST` | `/chat` | Send a review assistant chat request |
| `GET` | `/review-detective/evidence` | Find matching stored review evidence |
| `POST` | `/review-detective/causes` | Ask for AI causes tied to returned review IDs |
| `POST` | `/scrape-and-analyze` | Scrape and analyze ecommerce reviews |

> Full interactive API docs available at: `http://localhost:8000/docs`

### Verify it yourself

Run these commands from the repository root:

```bash
python -c "import ast, pathlib; p=pathlib.Path('frontend/components/sidebar.py'); t=ast.parse(p.read_text(encoding='utf-8')); n=next(x.value for x in t.body if isinstance(x,ast.Assign) and any(isinstance(y,ast.Name) and y.id=='NAV_GROUPS' for y in x.targets)); print(sum(len(g.elts[1].elts) for g in n.elts))"
python -c "import pathlib,re; s=pathlib.Path('backend/main.py').read_text(encoding='utf-8'); print(len(re.findall(r'^\\s*@(?:app|router)\\.(?:get|post|put|patch|delete)\\s*\\(',s,re.M)))"
cd backend
python -m pytest -q
```

Verified current results:

- Sidebar pages: **20**, with Gallery first and Gallery as the default
- FastAPI route decorators: **23**
- Backend tests: **90 passed**

---

## 📸 Screenshots

### 🚀 Dashboard

> Stored review metrics, a 7-day trend chart and sentiment breakdown donut chart

### 🔎 Single Analysis

> Real-time sentiment verdict card with polarity, confidence and word count

### 📈 Product Intelligence

> Gold/Silver/Bronze leaderboard with product scoring cards and scatter plot

### 📊 Aspect Analysis

> Polar radar chart across 7 product dimensions with glowing progress bars

### 🚫 Risk Management

> Auto-flagged banned products with negative severity bar and PDF export

---

## 👨‍💻 Author

**Faaiq Qaisar**

- 🎓 BS Computer Science (Post-ADP) — University of Education Lahore
- 💼 Data Analyst | Aspiring AI & Machine Learning Engineer
- 🚀 Internships: Qwetrum, Codiora House, DecodeLabs & FlyRank AI
- 🐙 GitHub: [@faaiqshiekh05-stack](https://github.com/faaiqshiekh05-stack)
- 💼 LinkedIn: [Connect with me](https://www.linkedin.com/in/faaiq-sheikh-934262299/)
---

## 📄 License

This project is licensed under the **MIT License** — feel free to use, modify and distribute.

---

<div align="center">

Built with **Python · FastAPI · Streamlit · MySQL**

⭐ **Star this repo** if you found it helpful!

</div>
