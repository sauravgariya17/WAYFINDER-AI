# WAYFINDER AI — Environment Setup

Never commit `.env` files or actual API keys/passwords. `.gitignore` excludes `.env` files.

## Backend (`backend/.env` locally)

Required variables:

- `DATABASE_URL` — SQLAlchemy PostgreSQL URL using psycopg. For Neon, use the URL from the Neon dashboard in this form: `postgresql+psycopg://USER:PASSWORD@HOST/DBNAME?sslmode=require`.
- `MIGRATION_DATABASE_URL` — optional direct Neon URL for Alembic when `DATABASE_URL` uses Neon’s `-pooler` endpoint. It falls back to `DATABASE_URL` when empty.
- `JWT_SECRET_KEY` — strong random secret string (at least 32 characters in production).

Optional variables (defaults are provided):

- `JWT_ALGORITHM` — default `HS256`
- `ACCESS_TOKEN_EXPIRE_MINUTES` — default `30`
- `REFRESH_TOKEN_EXPIRE_DAYS` — default `7`
- `CORS_ORIGINS` — comma-separated allowed frontend origins (default `http://localhost:5173,http://127.0.0.1:5173`)
- `ENVIRONMENT` — `development` or `production` (default `development`)
- `UPLOAD_DIR` — local storage directory for validated uploads (default `uploads`)
- `MAX_UPLOAD_SIZE_MB` — default `5`
- `LLM_PROVIDER` — `auto`, `gemini`, `openai`, or `fallback` (default `auto`)
- `GEMINI_API_KEY` — optional Google Gemini API key
- `OPENAI_API_KEY` — optional OpenAI API key
- `OPENAI_MODEL` — default `gpt-4o-mini`
- `GEMINI_MODEL` — default `gemini-2.0-flash`
- `WEATHER_PROVIDER` — `auto`, `openweather`, or `open_meteo` (default `auto`)
- `OPENWEATHER_API_KEY` — optional; falls back to Open-Meteo
- `MAPS_PROVIDER` — `osrm`, `mapbox`, or `google` (default `osrm`)
- `MAPBOX_ACCESS_TOKEN` — optional server-side token
- `GOOGLE_MAPS_API_KEY` — optional server-side key
- `EXCHANGE_RATE_API_URL` — optional currency rate endpoint

For local development, put `DATABASE_URL` and `JWT_SECRET_KEY` in `backend/.env`. To switch an existing local environment to Neon, change only `DATABASE_URL` and preserve the other settings. Neon connection URLs need `sslmode=require` and the `postgresql+psycopg` SQLAlchemy driver prefix. If using a pooled Neon URL for the app, set `MIGRATION_DATABASE_URL` to the direct Neon URL for Alembic.

## Frontend (`frontend/.env`)

- `VITE_API_BASE_URL` — backend base URL (default `http://127.0.0.1:8000`)

## Docker Compose

Copy `.env.deploy.example` to `.env` in the repository root and set `DATABASE_URL`, `JWT_SECRET_KEY`, `VITE_API_BASE_URL`, and `CORS_ORIGINS`. Docker Compose connects to Neon and does not start a local database. See [DEPLOYMENT.md](DEPLOYMENT.md).

## Run locally

### Backend

```powershell
cd backend
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
alembic upgrade head
python -m app.seed
uvicorn app.main:app --reload
```

### Tests

```powershell
cd backend
.\venv\Scripts\python.exe -m pytest -v
```

### Frontend

```powershell
cd frontend
npm install
npm run dev
```
