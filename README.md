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

| Feature                     | Description                                                                         |
| --------------------------- | ----------------------------------------------------------------------------------- |
| 🔎 **Single Analysis**      | Analyze any review in real-time with sentiment verdict, polarity & confidence score |
| 📂 **Batch Processing**     | Upload a CSV of reviews and analyze thousands at once                               |
| 🌐 **Web Scraper**          | Scrape live reviews from Daraz, Amazon, AliExpress, Noon, Flipkart & eBay           |
| 📊 **Aspect Analysis**      | Radar chart showing sentiment per product dimension (Battery, Quality, Price, etc.) |
| 📈 **Product Intelligence** | Leaderboard with scoring, star ratings, trend analysis & sentiment mix bars         |
| 🚫 **Risk Management**      | Auto-flag and ban products below configurable sentiment threshold                   |
| 📋 **Batch History**        | Browse, filter, load & delete all historical batch analyses                         |
| 📜 **Audit History**        | Full review audit trail stored in MySQL with CSV export                             |
| 🌐 **Multi-Language**       | Auto-detects and translates 50+ languages to English before analysis                |
| 📥 **PDF Export**           | Generate professional ban reports with one click                                    |
| 🔐 **Authentication**       | Secure login & registration system with session management                          |
| ⚙️ **Settings**             | Configurable ban threshold and translation toggle                                   |
| 🪩 **Gallery**               | First page after sign-in, with eight capability cards and a Three.js hero fallback  |
| 💬 **Floating Assistant**    | Shared chat panel with five quick prompts and a Ready status                       |

---

## 🪩 Current Gallery and implementation facts

### Navigation and appearance

- **Gallery** is the first sidebar page and the default page after sign-in. The sidebar contains **19 pages**.
- The app has matching **Light and Dark palette v3** themes. The Gallery presents **8 capability modules**.
- The Gallery hero attempts to load Three.js from `cdn.jsdelivr.net` and render a WebGL scene. A static orb remains as the fallback when WebGL or the CDN is unavailable.
- The floating assistant uses a glass-style panel, five quick prompts, and a **Ready** status. Quick prompts are sent to the configured backend LLM; their answers are not local canned responses.

### Verified counts

| Measure | Verified value |
| ------- | -------------- |
| Gallery capability modules | 8 |
| Sidebar pages | 19 |
| FastAPI route decorators in `backend/main.py` | 21 |
| Backend tests passing | 79 |

The backend test count was verified by running `python -m pytest -q` from `backend/`.

### Review-to-insight pipeline and limitations

1. **Input:** a single review, an uploaded batch, or reviews from a supported scraper source.
2. **Language handling:** Single Analysis detects the input language and can translate non-English text before submitting it.
3. **Sentiment:** TextBlob polarity is Positive above `0.1`, Negative below `-0.1`, and Neutral otherwise.
4. **Storage:** the backend stores reviews and their `SentimentResult` records.
5. **Analytics:** dashboard and report values are derived from stored review data. Aspect Analysis counts matches against seven keyword lists; it is not a learned aspect model.
6. **Assistant:** when configured, the backend LLM answers questions using the signed-in user's stored review data.

TextBlob is the only sentiment engine currently run by the app. BERT is a comparison label only; it is not loaded or run. The 3D hero requires browser WebGL and CDN access; otherwise the static orb is shown.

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
```

> Never commit your real `.env` file to GitHub. It is already listed in `.gitignore`.

---

## 📡 API Endpoints

| Method   | Endpoint                | Description                        |
| -------- | ----------------------- | ---------------------------------- |
| `POST`   | `/login`                | User authentication                |
| `POST`   | `/register`             | New user registration              |
| `POST`   | `/analyze`              | Single review sentiment analysis   |
| `POST`   | `/batch`                | Batch CSV analysis                 |
| `POST`   | `/scrape-and-analyze`   | Scrape & analyze ecommerce reviews |
| `GET`    | `/history`              | Fetch full review history          |
| `GET`    | `/batches`              | Get all batch records              |
| `GET`    | `/batches/{id}/reviews` | Get reviews for a specific batch   |
| `DELETE` | `/batches/{id}`         | Delete a batch                     |
| `GET`    | `/dashboard/metrics`    | Dashboard KPI metrics              |
| `GET`    | `/dashboard/product-sentiment` | Dashboard product sentiment |
| `DELETE` | `/history/singles`      | Clear single review history        |
| `DELETE` | `/history/clear`        | Wipe all history                   |

> Full interactive API docs available at: `http://localhost:8000/docs`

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
