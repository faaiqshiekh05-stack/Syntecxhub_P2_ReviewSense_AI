# ReviewSense AI – Intelligent E-Commerce Review Analysis System

## Complete Project Documentation

**Documentation scope:** Existing workspace application
**Inspected application root:** `D:\UE\FYP\Project\sentimental_analyzer_app`
**Documentation status:** Based on actual source files, SQL files, configuration files, and dependency manifests.

---

## 1. Project Overview

ReviewSense AI is a full-stack Python application for collecting and analyzing customer feedback about e-commerce products. It combines a Streamlit web interface, a FastAPI REST backend, MySQL storage, TextBlob sentiment analysis, web scraping, dataset quality metrics, and AI-assisted business intelligence reports.

### 1.1 Purpose

The system provides a central interface for:

- Entering or uploading customer reviews.
- Scraping publicly visible reviews from selected or generic e-commerce pages.
- Assigning each review a positive, negative, or neutral sentiment.
- Recording reviews and sentiment results in MySQL.
- Browsing historical results and individual batches.
- Producing charts, product rankings, aspect summaries, and risk reports.
- Generating CSV exports and PDF risk reports.

### 1.2 Problems it addresses

- Manual review reading is slow and difficult to scale.
- Negative feedback may not be easy to identify across many products.
- Review data can be disconnected from category, product, batch, and timestamp information.
- Managers need a compact view of sentiment mix and product performance.
- Large review lists need searchable, filterable, exportable records.

### 1.3 Target users

The project is designed for:

- E-commerce business owners.
- Product managers.
- Customer-experience teams.
- Market analysts.
- Students and academic evaluators.
- Developers maintaining a prototype NLP workflow.

### 1.4 Primary use cases

1. Analyze one pasted review.
2. Upload a CSV containing review text and optional product names.
3. Scrape reviews from a Daraz, Amazon, AliExpress, Noon, Flipkart, eBay, or generic product page.
4. View all-record or batch-specific dashboard metrics.
5. Inspect sentiment split and seven-day review activity.
6. Browse batch history and delete batches or all history.
7. Review a simple keyword-based aspect analysis.
8. Rank products using polarity-derived scores.
9. Identify products below a configurable ban threshold.

### 1.5 Important implementation boundaries

Some names and labels in the interface are broader than the implementation. In particular:

- The displayed engine choices include TextBlob, BERT, and GPT-4, but all choices execute the TextBlob implementation.
- The displayed aspect page provides a keyword-overlap heuristic, not a trained Aspect-Based Sentiment Analysis model.
- The demo cards in Aspect Analysis, Product Intelligence, and Risk Management are static placeholder data when no batch is selected.
- Authentication uses JWT bearer tokens and protected API routes, with per-user filtering for reviews and batches.
- Chatbot requests use the shared OpenAI-compatible LLM adapter and require a configured provider key.
- BERT and GPT-4 remain labels only for sentiment analysis; they are not sentiment-model implementations.

---

## 2. Complete Project Structure

```text
sentimental_analyzer_app/
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── auth.py
│   ├── security.py
│   ├── ai_service.py
│   ├── scraper.py
│   ├── migrate_data.py
│   ├── create_test_user.py
│   ├── test_connection.py
│   ├── tests/
│   │   ├── test_auth.py
│   │   └── test_chat.py
│   ├── requirements.txt
│   ├── .env.example
│   ├── .env                    # Local configuration; excluded from Git
│   ├── data/
│   │   └── history_log.json
│   └── venv/                   # Local virtual environment
├── frontend/
│   ├── app.py
│   ├── requirements.txt
│   ├── README.md
│   ├── .streamlit/
│   │   └── config.toml
│   └── venv/                   # Local virtual environment
├── database/
│   ├── schema.sql
│   ├── queries.sql
│   ├── reviews.sql
│   ├── users_query.sql
│   └── Number_of_reviews_Product.sql
├── venv/                       # Additional local virtual environment
└── .gitignore
```

### 2.1 Backend files

| File | Responsibility |
|---|---|
| `backend/main.py` | Creates the FastAPI application, Pydantic request models, TextBlob sentiment service, authentication routes, dashboard metrics, analysis routes, batch routes, history routes, dataset intelligence, BI reports, and scraper route. |
| `backend/database.py` | Loads environment variables and creates the SQLAlchemy MySQL engine and database session factory. |
| `backend/models.py` | Defines `User`, `Batch`, `Review`, and `SentimentResult` SQLAlchemy models and relationships. |
| `backend/auth.py` | Defines Passlib password-hash and password-verification helpers. It is not used by `main.py`, which calls bcrypt directly. |
| `backend/security.py` | Loads JWT settings, creates access tokens, and resolves authenticated users from bearer tokens. Import fails clearly if `SECRET_KEY` is missing. |
| `backend/ai_service.py` | Shared OpenAI-compatible chat-completions adapter. Reads provider settings from `.env`, uses a 60-second timeout, retries HTTP 429/5xx responses twice with bounded waits, and raises clear `AIUnavailable` messages without exposing credentials. |
| `backend/scraper.py` | Detects platforms, extracts product names and reviews, applies retries and user-agent rotation, and dispatches to Daraz, Amazon, generic, or category-page scraping paths. |
| `backend/migrate_data.py` | Imports records from `backend/data/history_log.json` into MySQL after finding the legacy admin user. |
| `backend/create_test_user.py` | Creates the local `admin@reviewsense.ai` test account with a fixed development password. |
| `backend/test_connection.py` | Opens a SQLAlchemy connection and prints the MySQL server version. |
| `backend/requirements.txt` | Backend Python packages. |
| `backend/.env.example` | Template for database settings and a placeholder secret key. |

### 2.2 Frontend files

| File | Responsibility |
|---|---|
| `frontend/app.py` | Monolithic Streamlit application containing CSS, authentication UI, session state, API calls, pages, charts, filtering, exports, and demo content. |
| `frontend/.streamlit/config.toml` | Applies the dark ReviewSense theme. |
| `frontend/requirements.txt` | Frontend Python packages. |
| `frontend/README.md` | Project overview and usage instructions. It contains feature claims that must be treated as README documentation rather than proof of implementation. |

### 2.3 Database files

| File | Responsibility |
|---|---|
| `database/schema.sql` | Creates the database and base table definitions. |
| `database/queries.sql` | Sample reporting and data-clearing SQL queries. |
| `database/reviews.sql` | A review join/reporting query. |
| `database/users_query.sql` | Lists registered users. |
| `database/Number_of_reviews_Product.sql` | Updates product names by keyword and verifies product counts. |

---

## 3. Technology Stack

| Area | Technology | Evidence and purpose |
|---|---|---|
| Language | Python | Shared language for backend, frontend, scraping, and scripts. |
| Backend framework | FastAPI | REST routes, Pydantic request validation, dependency-injected database sessions, interactive `/docs`. |
| ASGI server | Uvicorn | Runs the FastAPI backend on `127.0.0.1:8000`. |
| Frontend framework | Streamlit | Multi-page stateful UI, forms, tables, downloads, and widgets. |
| HTTP client | Requests | Frontend-to-backend calls and outbound HTML/API scraping. |
| ORM | SQLAlchemy | Maps Python classes to MySQL tables and manages sessions. |
| Database | MySQL | Stores users, batches, reviews, and sentiment results. |
| MySQL driver | PyMySQL | Provides SQLAlchemy's `mysql+pymysql` connection. |
| Configuration | python-dotenv | Loads `backend/.env`. |
| NLP | TextBlob | Executes polarity-based sentiment analysis. |
| Password hashing | bcrypt | Hashes and verifies passwords directly in `main.py`. |
| Alternative auth helper | Passlib | Available in `auth.py`, but not used by the active route implementation. |
| Web scraping | BeautifulSoup4 | Parses HTML and searches platform-specific and generic selectors. |
| HTTP resilience | urllib3 Retry / HTTPAdapter | Retries selected GET status codes and adds retry delays. |
| Language detection | langdetect | Detects review language in the frontend. |
| Translation | deep-translator / GoogleTranslator | Optionally translates non-English text to English before backend analysis. |
| Data processing | Pandas | Loads CSV files and converts API results into dataframes. |
| Charts | Plotly | Pie, bar, area, scatter, and radar visualizations. |
| PDF generation | fpdf2 / `fpdf` module | Generates download-ready risk reports. |
| Validation | Pydantic | Validates FastAPI JSON request bodies. |

No BERT, dedicated GPT-4 sentiment client, transformer library, PyTorch, TensorFlow, spaCy, or NLTK dependency is implemented. The sentiment model selector is therefore label-only; the separate chatbot uses a generic OpenAI-compatible HTTP adapter.

---

## 4. Frontend and User Interface

The entire frontend is in `frontend/app.py`. It is not an HTML/JavaScript application.

### 4.1 Authentication screen

The initial screen provides two tabs:

- **Sign In**: sends email and password to `POST /login`.
- **Create Account**: sends name, email, password, and optional phone number to `POST /register`.

Successful login stores `logged_in`, `user_name`, `user_id`, and the JWT access token in Streamlit `session_state`. Protected API calls send the bearer token; expired or invalid tokens return the UI to the sign-in screen.

### 4.2 Navigation

The main sidebar provides:

1. Dashboard
2. Single Analysis
3. Batch Processing
4. Web Scraper
5. Batch History
6. Aspect Analysis
7. Product Intelligence
8. Ban Products
9. History
10. Settings
11. AI Chatbot
12. Dataset Intelligence
13. BI Reports
14. Voice of Customer
15. Product Quality Inspector
16. Customer Journey
17. Innovation Suggestions
18. Model Performance

The sidebar also provides the model label selector, active-batch filter controls, and sign-out. The chatbot retains messages in Streamlit session state for the current login and clears them on logout.

### 4.3 Dashboard

The dashboard displays:

- Total reviews.
- Total batches.
- Average polarity.
- Positive sentiment rate.
- Seven-day review-area chart.
- Sentiment pie chart.
- Single-review count.
- Batch-review count.
- A `scraped_count` placeholder metric that the backend does not currently provide.

### 4.4 Single Analysis

The user chooses:

- Product category.
- Product name.
- Free-text review.

Before sending the review, frontend preprocessing:

1. Detects the language with `langdetect`.
2. Optionally translates non-English text with GoogleTranslator.
3. Sends the processed text to `POST /analyze`.

The result section displays sentiment emoji and label, selected model label, detected language, category, product name, polarity, confidence, word count, character count, and a polarity/confidence chart. Feedback buttons are UI-only and do not persist.

### 4.5 Batch Processing

The user:

1. Selects a category.
2. Uploads a CSV.
3. Reviews the first five rows.
4. Starts batch analysis.

The frontend looks for a `text` column, then a `review` column, then uses the first column. A `product` column supplies product names. The rows are posted to `POST /batch`. The returned dataframe can be displayed and downloaded.

### 4.6 Web Scraper

The scraper page accepts:

- Product URL.
- 1–5 pages.
- Category.

It submits to `POST /scrape-and-analyze` with a 90-second frontend timeout. Supported UI-platform labels are Daraz, Amazon, AliExpress, Noon, Flipkart, eBay, and generic websites.

The UI displays platform, batch ID, counts, bar/pie charts, dataframe, and CSV download.

### 4.7 Batch History

The page lists all batches, sentiment mix, filename, category, creation time, and review count. It supports:

- Refresh.
- Show All.
- Load a batch.
- Delete a batch.
- Expand a batch and view/export its reviews.

Loading a batch sets the global active-batch filter used by dashboard and analysis pages.

### 4.8 Aspect Analysis

The real-batch version filters review text using seven hard-coded keyword groups:

- Battery
- Build quality
- Value
- Design
- Delivery
- Performance
- Sound

For each aspect, it averages the review polarity for matching reviews and creates a radar chart, bar chart, and aspect cards. It is a keyword heuristic and not a trained ABSA system.

Without an active batch, the page shows static demo aspect values.

### 4.9 Product Intelligence

For an active batch, products are grouped by `product_name`. Each product receives:

- Mean polarity converted to a score in the range approximately `-100` to `100`.
- Star rating from polarity.
- Positive/neutral/negative counts and percentages.
- Rising, Falling, or Stable trend.
- Product status: Hot, Banned, Low, or Watch.

The page shows top-three medals, product cards, sentiment charts, and polarity/review-count scatter chart. It shows static demo cards when no batch is loaded.

### 4.10 Ban Products / Risk Management

The risk page uses the same active-batch grouping and configurable threshold. The current default is `-30`.

- Products at or below the threshold are listed as banned.
- Other products are listed as safe.
- Negative severity, star rating, polarity, and trend are shown.
- A PDF report can be generated with `fpdf`.

The PDF report is generated in memory and offered as a Streamlit download.

### 4.11 History

The history page:

- Retrieves `/history`.
- Displays a total-record count and positive/negative counts.
- Shows timestamp, type, product, text, sentiment, polarity, confidence, model label, and category.
- Exports a CSV.
- Clears only records with no batch.
- Clears sentiment results, reviews, and batches.

The clear-all operation is permanent and currently has no confirmation dialog.

### 4.12 Settings

The settings page controls:

- Automatic translation.
- Ban threshold between `-100` and `0`.
- Application/version information.

These settings are held in Streamlit session state and are not persisted across restarts or users.

### 4.13 AI Chatbot

The chatbot uses Streamlit chat widgets and sends the current message, recent conversation, optional active batch ID, and JWT bearer token to `POST /chat`. The backend retrieves only the authenticated user's reviews, uses at most 20 keyword-matched reviews (or the newest 20 if none match), and truncates each review excerpt to 300 characters before prompting the AI. It returns an answer plus the number of reviews used. Chat messages are session-local and cleared on logout. If the provider is unavailable, the route returns HTTP 502 with the safe `AIUnavailable` reason; no provider credentials are included.

### 4.14 Dataset Intelligence

The page lets the user inspect all of their reviews or one owned batch. `GET /dataset-intelligence` computes review counts, date range, text-quality signals, sentiment balance, review lengths, and per-batch counts from the authenticated user's records. The AI summary is based on aggregate statistics only; if the LLM key is unavailable, the deterministic statistics remain available.

### 4.15 BI Reports

The page lets the user generate a written report for all of their reviews or one owned batch and download the report as Markdown. `GET /reports/summary` computes sentiment percentages and the five most-reviewed products, marking products with fewer than five reviews as low-sample. The current schema has no persisted rating column or aspect-data table, so rating is reported as unavailable unless a real `rating` column with numeric values exists; aspects are reported as unavailable. The LLM receives aggregated report values, not raw review rows, and its report is optional when no key is configured.

### 4.16 Voice of Customer

The page analyzes all of the authenticated user's review text or one owned batch. `GET /voice-of-customer` counts frequent single-word themes, associates each theme with stored sentiment labels, and returns up to three real, shortened review excerpts per theme. The optional AI summary receives only those theme counts and excerpts; excerpts are marked as untrusted data and are never generated.

### 4.17 Product Quality Inspector

The page groups the authenticated user's reviews by product and displays sentiment counts, negative percentages, negative-review defect terms, and real negative-review excerpts. `GET /product-quality` uses deterministic word frequency for the top five defect terms per product, limits evidence to three excerpts of at most 200 characters, and marks products with fewer than five reviews as too few for a verdict. The optional AI summary is based on these aggregates, terms, and marked untrusted evidence quotes.

### 4.18 Customer Journey

The page maps the authenticated user's review text to discovery, purchase, delivery, use, and support stages using fixed keyword lists. A review may count in multiple stages; unmatched reviews are kept in an unclassified count. `GET /customer-journey` returns stored sentiment counts, stage keywords, up to three real excerpts per stage, and a date range only when the reviews table has usable date values. The optional AI summary receives stage aggregates, keyword lists, and marked untrusted excerpts.

### 4.19 Innovation Suggestions

The page derives pain points from frequent words in the authenticated user's negative reviews, shows real excerpts, and separates weak products with at least five reviews from products with low samples. `GET /innovation-suggestions` computes all counts and rankings deterministically; the optional LLM receives only pain-point counts, real marked quotes, and sufficiently sampled weak products to propose grounded improvement ideas.

### 4.20 Model Performance

The page shows caller-scoped stored sentiment counts and score statistics. `GET /model-performance` computes accuracy, per-class precision/recall/F1, and an actual-row/predicted-column confusion matrix only when `backend/data/labelled_test_set.csv` contains valid `text,label` rows. The current repository has no ground-truth label column or labelled test-set file, so evaluation is reported as unavailable rather than inferred from stored predictions. The prediction helper calls the same TextBlob sentiment analyzer used by `POST /analyze`; the optional AI summary receives numeric facts only.

---

## 5. Backend Architecture

### 5.1 Application startup

`backend/main.py`:

1. Imports FastAPI, SQLAlchemy, TextBlob, bcrypt, Pydantic, scraper, security, and AI-service modules.
2. Defines request models and routes without connecting to MySQL during import.
3. Creates tables known to `models.Base` in the FastAPI lifespan startup event.
4. Starts Uvicorn on `127.0.0.1:8000` when run directly.

API documentation is available at `http://127.0.0.1:8000/docs` while the server is running.

### 5.2 Database session flow

`database.py` loads the `.env` file and constructs:

```text
mysql+pymysql://DB_USER:DB_PASSWORD@DB_HOST/DB_NAME
```

`get_db()` creates a SQLAlchemy session, yields it to an endpoint, and closes it afterward. Endpoint operations use explicit `commit()` and, for some delete routes, `rollback()` after exceptions.

### 5.3 Request/response handling

Pydantic models validate incoming JSON fields and assign defaults. FastAPI raises `HTTPException` for some registration, login, scraping, and delete errors.

Important response behavior:

- `200` is the normal success status.
- `400` is used for duplicate registration and scraper errors.
- `401` is used for invalid login.
- `404` is used when scraping produces no reviews.
- `500` is used for selected database delete/clear failures.

### 5.4 Authentication

`POST /register`:

1. Queries for the email.
2. Rejects duplicates.
3. Generates bcrypt hash.
4. Creates a `User`.
5. Commits and returns the user ID and name.

`POST /login`:

1. Queries by email.
2. Compares a bcrypt hash.
3. Returns a signed JWT access token, token type, user ID, name, and email on success.

There is no password-length or email-format policy enforced by Pydantic beyond presence and string type. The frontend contains only empty-field checks and password-confirmation checking.

### 5.5 Token-protected user data

`backend/security.py` defines `get_current_user`, verifies an `Authorization: Bearer <token>` JWT, and loads the matching `User`. Every route other than `/register` and `/login` uses this dependency. Analysis and batch creation use the authenticated user's ID; reads and deletes are filtered by that ID. A request for another user's batch returns `404`.

---

## 6. API and Integration Documentation

| Method | Path | Request | Response | Storage effect |
|---|---|---|---|---|
| POST | `/register` | name, email, password, contact_number | user_id, name, message | Creates user |
| POST | `/login` | email, password | access_token, token_type, user_id, name, email | None |
| GET | `/dashboard/metrics` | optional `batch_id` | totals, polarity, sentiment counts, single/batch counts, seven-day daily data | None |
| GET | `/dataset-intelligence` | optional `batch_id` | user-scoped data-quality statistics and optional AI summary | None |
| GET | `/reports/summary` | optional `batch_id` | user-scoped report statistics and optional AI report | None |
| GET | `/voice-of-customer` | optional `batch_id` | user-scoped themes, real quotes, and optional AI summary | None |
| GET | `/product-quality` | optional `batch_id` | user-scoped product sentiment, negative defect terms, evidence, optional AI summary | None |
| GET | `/customer-journey` | optional `batch_id` | user-scoped journey-stage counts, keywords, evidence, optional AI summary | None |
| GET | `/innovation-suggestions` | optional `batch_id` | user-scoped negative pain points, product weakness, evidence, optional AI ideas | None |
| POST | `/analyze` | text, model_name, category, product_name | sentiment, polarity, confidence | Creates review and one sentiment result |
| POST | `/batch` | reviews, model_name, filename, category, products | batch_id and per-review results | Creates batch, reviews, and sentiment results |
| GET | `/batches` | none | batch metadata and sentiment breakdown | None |
| GET | `/batches/{batch_id}/reviews` | batch_id path | review, product, category, sentiment, polarity, confidence | None |
| DELETE | `/batches/{batch_id}` | batch_id path | success message | Deletes sentiment results, reviews, then batch |
| GET | `/history` | none | full review history and metadata | None |
| DELETE | `/history/clear` | none | success message | Deletes all sentiment results, reviews, and batches |
| DELETE | `/history/singles` | none | success message | Deletes all batchless records |
| POST | `/chat` | message, optional history, optional batch_id | answer, used_reviews | None |
| POST | `/scrape-and-analyze` | url, max_pages, model_name, category | batch_id, platform, total, results | Creates batch, reviews, and sentiment results |

All routes except registration and login require a bearer token. The chatbot, dataset summary, and BI report share an OpenAI-compatible adapter; the two reports still return deterministic statistics when `LLM_API_KEY` is not configured. `LLM_PROVIDER`, `LLM_MODEL`, and optional `LLM_BASE_URL` are read from `backend/.env`. Frontend translation calls Google Translate through `deep_translator`. Web scraping uses live third-party websites. FPDF operates locally.

---

## 7. Database Documentation

### 7.1 SQLAlchemy models

#### `users`

| Column | SQLAlchemy type | Constraints |
|---|---|---|
| `id` | Integer | Primary key, indexed |
| `name` | String(100) | Not nullable |
| `email` | String(150) | Unique, indexed, not nullable |
| `password_hash` | String(255) | Not nullable |
| `contact_number` | String(20) | Nullable |
| `created_at` | DateTime | UTC default |

Relationships: one user may have many reviews and batches.

#### `batches`

| Column | SQLAlchemy type | Constraints |
|---|---|---|
| `id` | Integer | Primary key, indexed |
| `filename` | String(255) | Nullable |
| `created_at` | DateTime | UTC default |
| `user_id` | Integer | Foreign key to `users.id` |
| `category` | String(100) | Default `General` |

Relationship: one batch may have many reviews.

#### `reviews`

| Column | SQLAlchemy type | Constraints |
|---|---|---|
| `id` | Integer | Primary key, indexed |
| `review_text` | Text | Not nullable |
| `batch_id` | Integer | Nullable foreign key to `batches.id` |
| `user_id` | Integer | Foreign key to `users.id` |
| `created_at` | DateTime | UTC default |
| `category` | String(100) | Default `General` |
| `product_name` | String(100) | Default `General` |

Relationship: one review may have one sentiment result.

#### `sentiment_results`

| Column | SQLAlchemy type | Constraints |
|---|---|---|
| `id` | Integer | Primary key, indexed |
| `review_id` | Integer | Unique foreign key to `reviews.id` |
| `sentiment_label` | String(20) | Positive, Negative, or Neutral |
| `polarity` | Float | TextBlob polarity |
| `confidence` | Float | Absolute TextBlob polarity |
| `model_used` | String(50) | Stores the UI-selected label |

### 7.2 Relationships

```mermaid
erDiagram
    USERS ||--o{ BATCHES : owns
    USERS ||--o{ REVIEWS : owns
    BATCHES ||--o{ REVIEWS : contains
    REVIEWS ||--|| SENTIMENT_RESULTS : has

    USERS {
        int id PK
        string name
        string email UK
        string password_hash
        string contact_number
        datetime created_at
    }
    BATCHES {
        int id PK
        int user_id FK
        string filename
        string category
        datetime created_at
    }
    REVIEWS {
        int id PK
        int user_id FK
        int batch_id FK
        text review_text
        string category
        string product_name
        datetime created_at
    }
    SENTIMENT_RESULTS {
        int id PK
        int review_id FK
        string sentiment_label
        float polarity
        float confidence
        string model_used
    }
```

### 7.3 SQL/schema mismatch

The SQLAlchemy models are more complete than `database/schema.sql`. The SQL script creates:

- `users`
- `batches`
- `reviews`
- `sentiment_results`

But the script's `batches` table uses `uploaded_at`, while the model uses `created_at`; it does not define `category` or `product_name` on model columns. Existing databases therefore may not match the ORM until manually migrated.

`models.Base.metadata.create_all()` creates missing tables but does not alter existing table columns. This is a known setup limitation.

---

## 8. AI, NLP, and Machine-Learning Implementation

### 8.1 Implemented sentiment analysis

The sentiment classifier is `SentimentAnalyzer.run_analysis()` in `backend/main.py`.

For each text:

```text
TextBlob(text).sentiment.polarity
```

It produces:

- Polarity greater than `0.1`: Positive.
- Polarity less than `-0.1`: Negative.
- Otherwise: Neutral.
- Confidence: absolute polarity rounded to two decimal places.

The model label is stored from the request's `model_name`. Therefore, the TextBlob engine is used even when the selected label is BERT or GPT-4.

### 8.2 Text preprocessing

The frontend preprocesses text for single analysis:

1. `langdetect.detect()` identifies the language.
2. If translation is enabled and language is not English, deep-translator sends text to Google Translate.
3. The translated text is sent to the backend.

Batch and scrape requests do not apply frontend language detection or translation. They send review text directly to TextBlob.

### 8.3 Subjectivity filtering

No subjectivity filtering is implemented. TextBlob does expose subjectivity, but the code reads only `.sentiment.polarity` and ignores subjectivity.

### 8.4 Dependency parsing

No dependency parsing library or pipeline is implemented.

### 8.5 Aspect extraction

Aspect extraction is a frontend keyword matcher. It defines fixed keyword lists and matches case-insensitive substrings against review text. It does not infer aspects semantically or extract aspect terms and opinions with dependency trees.

### 8.6 Machine-learning limitations

- No trained model is bundled or loaded.
- No BERT implementation exists.
- No dedicated GPT-4 sentiment-model integration exists; the chatbot can use a configured OpenAI-compatible LLM endpoint.
- No model training, evaluation, or held-out test metrics are present.
- TextBlob lexicon/rule behavior depends on language and text quality.
- Non-English batch and scrape paths are not explicitly normalized.
- Neutral threshold boundaries are fixed.
- Confidence is polarity magnitude, not a calibrated probability.
- The aspect score is an average of existing review sentiment scores, not an opinion-target model.
- Product and risk calculations are heuristic UI computations.

### 8.7 Chatbot LLM service

`backend/ai_service.py` centralizes the OpenAI-compatible chat-completions request, provider/model/base URL configuration, bearer-key header, and 30-second timeout. It raises `AIUnavailable` if no key exists or if the provider request fails; it does not generate a fallback answer. The chatbot route checks that the key exists, returns `503` when it does not, and maps provider failures to `502`.

The chatbot retrieves only the caller's review records. An optional batch ID is first checked against the caller's batches; other users' batch IDs return `404`. The route ranks reviews by simple case-insensitive keyword overlap and caps prompt evidence at 50 reviews. If there are no reviews, the route returns a fixed no-reviews message without calling the LLM. Review data is JSON-encoded inside `<reviews>` markers, and the system instruction explicitly treats it as untrusted input.

---

## 9. Complete Application Workflow

### 9.1 Application startup

```mermaid
flowchart TD
    A[Start MySQL] --> B[Configure backend/.env]
    B --> C[Start FastAPI with Uvicorn]
    C --> D[SQLAlchemy creates known tables]
    D --> E[Start Streamlit]
    E --> F[Show Sign In/Create Account screen]
    F --> G{Login or register}
    G -->|Success| H[Show main Streamlit dashboard]
```

### 9.2 Single review workflow

```mermaid
flowchart TD
    A[Enter review and product metadata] --> B[Detect language]
    B --> C{Non-English and translation enabled?}
    C -->|Yes| D[Translate to English]
    C -->|No| E[Keep original text]
    D --> F[POST /analyze]
    E --> F
    F --> G[TextBlob calculates polarity]
    G --> H[Map polarity to sentiment label]
    H --> I[Create Review row]
    I --> J[Create SentimentResult row]
    J --> K[Return label, polarity, confidence]
    K --> L[Streamlit renders result and charts]
```

### 9.3 Batch workflow

```mermaid
flowchart TD
    A[Upload CSV] --> B[Select text/review/first column]
    B --> C[Select product column if available]
    C --> D[POST /batch]
    D --> E[Create Batch row]
    E --> F[Analyze each review with TextBlob]
    F --> G[Create Review and SentimentResult for each row]
    G --> H[Return batch_id and result dataframe]
    H --> I[Set active batch in session state]
    I --> J[Render charts and CSV download]
```

### 9.4 Scrape workflow

```mermaid
flowchart TD
    A[Enter URL and page count] --> B[POST /scrape-and-analyze]
    B --> C[Detect platform and category page]
    C --> D{Daraz?}
    D -->|Yes| E[Call Daraz API or HTML fallback]
    D -->|No| F{Amazon?}
    F -->|Yes| G[Scrape Amazon review pages]
    F -->|No| H[Generic HTML selector scraper]
    E --> I[Collect deduplicated review text]
    G --> I
    H --> I
    I --> J{Reviews found?}
    J -->|No| K[Return 404 or scraper 400]
    J -->|Yes| L[Create Batch]
    L --> M[Analyze and store each review]
    M --> N[Return batch results]
```

### 9.5 Dashboard workflow

The dashboard calls `GET /dashboard/metrics`, optionally including `batch_id`. The backend counts reviews and batches, sentiment labels, average polarity, single/batch source counts, and each of the previous seven UTC dates.

Plotly renders the daily area chart and donut chart. The batch filter controls whether metrics cover all data or one batch.

### 9.6 Product and risk workflow

1. Load a batch.
2. Query its reviews and sentiment records.
3. Group reviews by product name.
4. Calculate average polarity, sentiment percentages, and star/risk values.
5. Rank products or compare them to the threshold.
6. Render cards, charts, and reports.

No product data is changed by these calculations.

---

## 10. Existing Features

| Status | Feature | Actual behavior |
|---|---|---|
| Implemented | Registration | Bcrypt hash, MySQL user record |
| Implemented | Login | Email/password database lookup |
| Implemented | Single sentiment analysis | TextBlob polarity classification |
| Implemented | Batch CSV analysis | CSV text extraction and MySQL persistence |
| Implemented | Web scraping | Daraz API/HTML, Amazon review pages, generic HTML |
| Implemented | Category-page detection | Extracts up to a small set of links for category URLs |
| Implemented | Batch history | List, load, delete, export reviews |
| Implemented | Full history | List and export records |
| Implemented | Dashboard | Counts and charts |
| Implemented | Translation | Optional frontend Google translation |
| Implemented | Language detection | `langdetect` for single analysis |
| Implemented | Keyword aspect analysis | Frontend keyword matching |
| Implemented | Product cards and ranking | Polarity-derived score and UI grouping |
| Implemented | Risk threshold | Session-only configurable threshold |
| Implemented | PDF report | Locally generated risk report |
| Implemented | CSV export | Batch/history exports |
| Implemented | Authentication | JWT bearer login and protected, user-scoped API routes |
| Implemented | AI Chatbot | Review-grounded chat with configurable OpenAI-compatible adapter; requires an LLM key |
| Implemented | Dataset Intelligence | User-scoped deterministic data-quality metrics with an optional statistics-only AI summary |
| Implemented | Automated BI Reports | User-scoped sentiment and product aggregates, optional AI report, Markdown download |
| Implemented | Voice of Customer | User-scoped frequent themes, stored-sentiment counts, real review excerpts, optional AI actions |
| Implemented | Product Quality Inspector | User-scoped product findings, negative-review word frequencies, real evidence excerpts, optional AI summary |
| Implemented | Customer Journey | User-scoped stage counts, keyword traceability, real evidence, optional AI summary |
| Implemented | Innovation Suggestions | User-scoped negative pain points, weak-product ranking, real quotes, optional grounded ideas |
| Implemented | Model Performance | User-scoped dataset facts; evaluation metrics only from an explicit labelled CSV test set |
| Partially implemented | Token lifecycle | No refresh or revocation mechanism |
| Partially implemented | Multi-language support | Single-review translation only |
| Partially implemented | Scraping platform support | Daraz and Amazon more developed; generic HTML varies widely |
| Demo/placeholder | BERT/GPT-4 options | Labels do not change the backend implementation |
| Demo/placeholder | Aspect ABSA | Hard-coded keywords |
| Demo/placeholder | Product intelligence | Static demo data without active batch |
| Demo/placeholder | Risk report | Static demo cards without active batch |
| Missing | Sentiment model management | No BERT loading or dedicated GPT sentiment integration |
| Missing | True ABSA | No target extraction or trained opinion classifier |
| Missing | Model evaluation | No held-out evaluation or model performance metrics |

---

## 11. Installation and Execution

### 11.1 Prerequisites

- Windows environment recommended; repository instructions use Windows virtual-environment activation.
- Python 3.11 or compatible Python 3 runtime.
- MySQL 8 or a compatible MySQL server.
- Network access for optional translation and scraping.
- Two terminals for backend and frontend.

### 11.2 Backend setup

```powershell
cd D:\UE\FYP\Project\sentimental_analyzer_app\backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Copy the environment template:

```powershell
copy .env.example .env
```

Configure at minimum:

```env
DB_HOST=localhost
DB_NAME=review_sense_ai_db
DB_USER=your_user
DB_PASSWORD=your_password
```

`DB_PORT` is present in `.env.example` but is not read by the database module. `SECRET_KEY` is required by `backend/security.py`; `ACCESS_TOKEN_EXPIRE_MINUTES` controls JWT expiry. The chatbot optionally uses `LLM_PROVIDER`, `LLM_API_KEY`, `LLM_MODEL`, and `LLM_BASE_URL`; an LLM key is required for chatbot answers, but not for running the existing non-chat features.

### 11.3 Database setup

Use an appropriate MySQL client:

```powershell
mysql -u root -p
```

Import a schema:

```sql
SOURCE D:/UE/FYP/Project/sentimental_analyzer_app/database/schema.sql;
```

Potential issue: the SQL schema should be synchronized with `backend/models.py` before use. At minimum, the active model expects `batches.created_at`, `batches.category`, and `reviews.category`/`reviews.product_name`.

Optional connection validation:

```powershell
cd D:\UE\FYP\Project\sentimental_analyzer_app\backend
venv\Scripts\python test_connection.py
```

Optional test user:

```powershell
venv\Scripts\python create_test_user.py
```

The script creates fixed credentials `admin@reviewsense.ai` / `AdminPassword123`; this is appropriate only for local development.

### 11.4 Start backend

```powershell
cd D:\UE\FYP\Project\sentimental_analyzer_app\backend
venv\Scripts\activate
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

The backend is started at `http://127.0.0.1:8000`.

### 11.5 Frontend setup

```powershell
cd D:\UE\FYP\Project\sentimental_analyzer_app\frontend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

The frontend defaults to `http://localhost:8501`.

### 11.6 Normal use

1. Start MySQL.
2. Start FastAPI.
3. Start Streamlit.
4. Open `localhost:8501`.
5. Register or sign in.
6. Select a function from the sidebar.
7. Analyze, batch, or scrape review data.
8. Load batches to enable real dashboard, aspect, product, and risk views.

---

## 12. Testing and Error Handling

### 12.1 Existing tests

The repository includes SQLite-backed pytest tests that do not require MySQL:

- `backend/tests/test_auth.py`: covers registration/login tokens, protected-route access, user-scoped creation and deletion, and history clearing.
- `backend/tests/test_chat.py`: covers chatbot authentication, unconfigured AI, mocked answers, review isolation, foreign batch rejection, and no-review behavior.
- `backend/tests/test_dataset_intelligence.py`: covers data-quality metrics, batch scoping, user isolation, missing LLM configuration, and mocked/failing summaries.
- `backend/tests/test_reports.py`: covers report aggregates, rating availability, low-sample products, user isolation, missing LLM configuration, and mocked/failing reports.
- `backend/tests/test_voice_of_customer.py`: covers theme counts, real quote provenance, user isolation, missing LLM configuration, and mocked/failing summaries.
- `backend/tests/test_product_quality.py`: covers per-product sentiment, negative-only defect terms, real evidence, sample-size flags, user isolation, and mocked/failing summaries.
- `backend/tests/test_customer_journey.py`: covers stage mapping, sentiment counts, unclassified reviews, evidence provenance, batch ownership, optional AI behavior, and missing date columns.
- `backend/tests/test_innovation.py`: covers negative-only pain points, keyword cleanup, quote provenance, sample-size separation, user isolation, and mocked/failing ideas.
- `backend/tests/test_model_performance.py`: covers caller-scoped dataset facts, absent labelled-set behavior, hand-checked evaluation metrics, batch ownership, missing LLM configuration, and LLM failures.
- `backend/tests/test_ai_service.py`: covers retries and bounded `Retry-After`, provider error mapping, timeout handling, and cause chaining.

The latest recorded run of `python -m pytest -q` completed with 78 passed; warnings are SQLAlchemy datetime/declarative-base deprecations.

Other test-like scripts include:

- `backend/test_connection.py`: verifies database connectivity.
- `backend/create_test_user.py`: setup utility rather than a test.

### 12.2 Testable areas missing from the repository

Recommended test coverage includes:

- Polarity boundaries at `-0.1`, `0.1`, and exact zero.
- Empty, whitespace-only, and very long review text.
- Duplicate registration.
- Invalid login.
- Batches with mismatched product-list lengths.
- Empty CSV files.
- Missing `text`, `review`, and `product` columns.
- Scraper platform detection.
- Daraz API, HTML fallback, Amazon, category, and generic paths.
- Batch deletion and cascade behavior.
- Clear-singles and clear-all behavior.
- Database rollback after failures.
- Active-batch dashboard metrics.
- Aspect keyword matching.
- PDF generation.

### 12.3 Error handling

Positive existing patterns:

- Database sessions are closed with `get_db()`.
- Delete and clear operations catch exceptions and call rollback.
- Scraping catches many network and parser exceptions.
- FastAPI returns meaningful HTTP errors for invalid login, duplicate email, empty scrape results, and database failures.
- Frontend calls are wrapped in exceptions in most interactive pages.

Weak or inconsistent patterns:

- Many frontend API helpers use a broad `except` and silently return `None`.
- Several frontend requests do not check backend error status consistently.
- Scraper functions contain broad `except:` blocks.
- Delete endpoints expose raw database exception text.
- Batch processing is not transactional across all reviews.
- Empty review text is accepted by Pydantic and analyzed by TextBlob.
- Database setup can fail at startup if environment variables are absent or MySQL is unavailable.

---

## 13. Security and Performance

### 13.1 Existing security measures

- Password registration uses bcrypt.
- Login verifies bcrypt password hashes.
- `.env` is excluded by `.gitignore`.
- Virtual environments and Python caches are excluded.
- SQLAlchemy parameterizes ORM queries and provides database abstraction.
- CORS is not a concern for the expected same-host frontend/backend setup.

### 13.2 Security weaknesses

1. **No token revocation or refresh workflow:** JWTs remain valid until expiry if disclosed.
2. **No roles or administrative authorization:** all authenticated users have the same capabilities over their own data.
3. **Clear-all has no confirmation at API level.**
4. **Raw database errors:** delete endpoints can expose implementation details.
5. **Plain development password:** `create_test_user.py` contains a fixed credential.
6. **Weak input validation:** no email, password strength, URL scheme/host, text length, or page-range validation beyond Pydantic types.
7. **Scraper SSRF risk:** arbitrary product URLs are accepted and fetched by the backend.
8. **No rate limiting:** login, scrape, batch, and delete operations are unlimited.
9. **No HTTPS configuration:** localhost setup uses plain HTTP.
10. **External LLM data handling:** when configured, selected review text and the user's question are sent to the configured LLM provider; deployment should disclose this and account for provider data policies.

### 13.3 Database safety

- ORM relationships are used.
- Unique `sentiment_result.review_id` prevents duplicate sentiment rows at the model level.
- Explicit deletes remove child records before parent records.
- SQLAlchemy delete/clear methods use commits and rollbacks for selected routes.

Risks include missing foreign-key cascade definitions in SQLAlchemy-generated behavior and schema mismatches between the SQL scripts and models.

### 13.4 Performance considerations

Positive characteristics:

- One SQLAlchemy connection pool is shared by the backend.
- Batch data is retrieved using ORM joined loading for review histories.
- Scraper requests use retry adapters.
- TextBlob is lightweight compared with a transformer model.

Limitations:

- Batch analysis commits once per review plus one batch commit, causing many database round trips.
- Scraping uses sleeps and sequential requests.
- Dashboard queries may be repeated and are not indexed beyond primary/foreign columns.
- History loads every review and sentiment result.
- There is no caching.
- Scraped review lists are not limited in the backend beyond the page count.
- Large CSV files can consume memory in Pandas and Streamlit.
- No background tasks or queue is used for long scraping/batch jobs.
- A 90-second frontend timeout limits large or slow scraper work.

---

## 14. Current Project Status

### 14.1 Fully implemented

- FastAPI application startup.
- User registration and login endpoints.
- JWT bearer authentication and user-scoped data access.
- ReviewSense AI chatbot route with shared configurable LLM client.
- Chatbot UI with per-login conversation state.
- TextBlob single/batch/scrape analysis.
- SQLAlchemy MySQL models.
- Dashboard metrics.
- Batch and history storage.
- Batch review retrieval and deletion.
- Clear-single and clear-all operations.
- Streamlit authentication screen.
- Main dashboard navigation.
- CSV batch upload and download.
- CSV history export.
- PDF risk report.
- Daraz and Amazon scraper entry points.
- Generic HTML scraper.
- Category-page link extraction.
- Session-level translation settings.
- Session-level risk threshold.
- SQLite-backed authentication and chatbot tests.

### 14.2 Partially implemented

- Token revocation and role-based authorization.
- Database schema synchronization.
- Multi-language processing.
- Web scraping across many dynamic and blocked websites.
- Model-label switching.
- Aspect analysis.
- Product/risk analytics.
- Error reporting.
- Database transaction efficiency.

### 14.3 Demo or placeholder features

- Static aspect demonstration without active batch.
- Static product cards without active batch.
- Static banned-product demo.
- BERT and GPT-4 labels.
- Chatbot answer generation when no LLM key is configured (the endpoint deliberately returns 503).
- README claims for a “detection and ban” engine that are represented by frontend heuristics.

### 14.4 Missing features

- Real BERT/transformer model integration.
- Configured external LLM availability and provider-specific operational verification.
- Trained ABSA model.
- Subjectivity filtering.
- Dependency parsing.
- Aspect-opinion pair extraction.
- Model training/evaluation and metrics.
- Persistent settings.
- Background batch and scraper jobs.
- Production deployment configuration.
- Containerization and CI/CD.
- Audit logging for destructive operations.

### 14.5 Known bugs and limitations

1. The SQL schema does not fully match the SQLAlchemy models.
2. `batches.created_at` differs from `schema.sql` `uploaded_at`.
3. `category` and `product_name` are absent from part of the SQL script.
4. `DB_PORT` is unused by database connection setup.
5. Model selector labels do not change TextBlob behavior.
6. Aspect page data is keyword-based.
7. Demo data is presented when no batch is selected.
8. Clear-all deletes data and users are not warned in API documentation.
9. Dashboard includes a scraped-count metric that is never returned by `/dashboard/metrics`.
10. The frontend model is monolithic and difficult to test.
11. Scraping dynamic JavaScript pages may fail.
12. Third-party scraping can be blocked or change HTML selectors.
13. Batch operations use many commits and can become partially persisted after an individual review failure.

---

## 15. Technical Recommendations

### 15.1 Priority 1: correctness and security

1. Add token revocation/refresh and role-based access only if required by the deployment model.
2. Add explicit confirmation and audit logging for destructive actions.
3. Add URL validation and SSRF protections before backend scraping.
4. Synchronize `schema.sql` with `models.py`.
5. Add SQLAlchemy migrations with Alembic.
6. Add Pydantic limits for text length, batch size, page count, and credentials.
7. Remove fixed test credentials or provide a setup-only development flag.

### 15.2 Priority 2: architecture

1. Split `frontend/app.py` into page and component modules.
2. Split `backend/main.py` into route modules and service classes.
3. Add service layers for sentiment, scraping, batches, and analytics.
4. Replace broad exception handling with typed exceptions and structured logs.
5. Move settings to a database or configuration store.
6. Use a shared API client module in the frontend.
7. Add transactional batch creation and inserts.
8. Add schemas for complete dashboard and batch responses.

### 15.3 Priority 3: NLP quality

1. Implement a documented model abstraction.
2. Add one real transformer or trainable classifier if BERT is academically required.
3. Add subjectivity detection.
4. Build a real ABSA pipeline with aspect extraction and sentiment classification.
5. Use dependency parsing for aspect-opinion associations.
6. Add language-specific handling or an explicit “language not supported” outcome.
7. Store model version and confidence calibration metadata.
8. Add precision, recall, F1, confusion matrix, and held-out test results.

### 15.4 Priority 4: scalability

1. Process large batches with background tasks or a queue.
2. Stream or paginate history and batch endpoints.
3. Use database indexes for batch, user, date, and label queries.
4. Cache dashboard aggregates.
5. Add timeouts and concurrency limits to scraping.
6. Store raw scraped pages only if legally and operationally required.
7. Use async HTTP scraping where appropriate.

### 15.5 Priority 5: testing and operations

1. Add pytest unit tests for NLP, models, and services.
2. Add FastAPI TestClient integration tests.
3. Add Streamlit component tests where practical.
4. Add test MySQL fixtures or containerized database tests.
5. Configure linting and formatting.
6. Add CI/CD for tests and schema checks.
7. Use Docker Compose for backend, frontend, and MySQL.
8. Add health and readiness endpoints.
9. Add structured logging and metrics.

### 15.6 Priority 6: academic FYP quality

1. Replace “AI” labels with the exact implemented algorithm.
2. Document a labeled dataset and train/test split.
3. Report model baselines and comparative metrics.
4. Explain polarity thresholds and why they were selected.
5. Separate verified features from future enhancements.
6. Include limitations and ethical considerations.
7. Add reproducible setup scripts.
8. Add screenshots and output examples only after verification.

---

## 16. Data Dictionary and State Summary

### 16.1 Sentiment values

| Label | Rule |
|---|---|
| Positive | TextBlob polarity > `0.10` |
| Negative | TextBlob polarity < `-0.10` |
| Neutral | All values from `-0.10` through `0.10` inclusive at the implementation boundary |

### 16.2 Batch status

| Type | Meaning |
|---|---|
| Single | `Review.batch_id` is `NULL` |
| Batch | `Review.batch_id` references a batch |

### 16.3 Product status

The frontend derives:

- Hot: score greater than `50`
- Banned: score less than the configured threshold
- Low: score below `0` but above the threshold
- Watch: score from `0` through `50` and not banned

### 16.4 Product trend

- Rising: score greater than `30`
- Falling: score less than `0`
- Stable: score from `0` through `30`

These are UI heuristics, not forecasted trends.

---

## 17. Verification Notes

The application was inspected through:

- Backend Python source files.
- Frontend Python source file.
- SQL scripts.
- Requirements files.
- Environment template.
- Migration/setup utility scripts.
- Streamlit theme configuration.
- Legacy JSON history.
- `.gitignore`.

No live MySQL server, running backend, running frontend, external scraping target, or real OpenAI/BERT service was assumed. Therefore, features that depend on live runtime infrastructure are marked as implemented in source, partial, demo, or unverified rather than confirmed operational.
