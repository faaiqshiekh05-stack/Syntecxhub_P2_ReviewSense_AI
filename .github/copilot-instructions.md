# GitHub Copilot instructions for ReviewSense AI

## Project layout
- `backend/` — FastAPI + SQLAlchemy + MySQL + TextBlob. Entry point: `backend/main.py`. Run from inside `backend/` (imports are flat, e.g. `from database import ...`).
- `frontend/` — Streamlit app in `frontend/app.py` (one file, 1500+ lines). Calls the backend at `http://127.0.0.1:8000`.
- `database/` — raw MySQL scripts. `schema.sql` is out of date with `models.py`.

## Commands
- Backend: `cd backend && venv\Scripts\activate && uvicorn main:app --reload --host 127.0.0.1 --port 8000`
- Frontend: `cd frontend && venv\Scripts\activate && streamlit run app.py`
- DB check: `cd backend && venv\Scripts\python test_connection.py`
- Tests (once added): `cd backend && venv\Scripts\python -m pytest`

## Rules
- Keep secrets in `backend/.env` (never commit it, never print values).
- Do NOT hardcode `user_id=1` or any fixed user id. Use the authenticated current user.
- Do NOT claim BERT or GPT-4 is used while only TextBlob runs. Either implement it or rename the label.
- The current SQL `schema.sql` uses `batches.uploaded_at`; the ORM uses `batches.created_at` and `category`. Keep them in sync through migrations.
- Do not add `except:` with no exception type. Catch specific exceptions.
- Destructive endpoints (`DELETE /batches/{id}`, `DELETE /history/clear`, `DELETE /history/singles`) must require authentication.
- Change one area per pull request. Run pytest before you finish.
- Never put demo/mock data in real pages without a clear "DEMO" label.

## Known issues (check before editing)
- `frontend/package-lock.json` is an empty, unused file. Delete it.
- `new features.txt` in the parent folder is empty.
- `create_test_user.py` has a fixed password. Keep it dev-only.
- `backend/auth.py` uses passlib but `main.py` calls bcrypt directly. Pick one.
