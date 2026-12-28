# WAYFINDER AI — Environment Setup

Never commit `.env` files or actual API keys/passwords.

## Backend (`backend/.env`)

Required variables:
- `DATABASE_URL` — SQLAlchemy MySQL URL (`mysql+pymysql://user:password@localhost:3306/wayfinder_ai`)
- `JWT_SECRET_KEY` — Strong random secret string (at least 32 chars)

Optional variables (sensible defaults provided):
- `JWT_ALGORITHM` — default `HS256`
- `ACCESS_TOKEN_EXPIRE_MINUTES` — default `30`
- `REFRESH_TOKEN_EXPIRE_DAYS` — default `7`
- `CORS_ORIGINS` — comma-separated allowed origins (default `http://localhost:5173,http://127.0.0.1:5173`)
- `ENVIRONMENT` — `development` | `production` (default `development`)
- `UPLOAD_DIR` — local storage directory for validated uploads (default `uploads`)
- `MAX_UPLOAD_SIZE_MB` — default `5`
- `LLM_PROVIDER` — `auto` | `gemini` | `openai` | `fallback` (default `auto`)
- `GEMINI_API_KEY` — Google Gemini API key (optional)
- `OPENAI_API_KEY` — OpenAI API key (optional)
- `OPENAI_MODEL` — default `gpt-4o-mini`
- `GEMINI_MODEL` — default `gemini-2.0-flash`
- `WEATHER_PROVIDER` — `auto` | `openweather` | `open_meteo` (default `auto`)
- `OPENWEATHER_API_KEY` — OpenWeather API key (optional; falls back to free Open-Meteo API)
- `MAPS_PROVIDER` — `osrm` | `mapbox` | `google` (default `osrm`)
- `MAPBOX_ACCESS_TOKEN` — optional server-side token
- `GOOGLE_MAPS_API_KEY` — optional server-side key
- `EXCHANGE_RATE_API_URL` — optional currency rate endpoint

## Frontend (`frontend/.env`)
- `VITE_API_BASE_URL` — backend base URL (default `http://127.0.0.1:8000`)

## Installation & Running

### Backend
```powershell
cd backend
.\venv\Scripts\activate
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
