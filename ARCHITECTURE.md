# WAYFINDER AI — System Architecture

## Overview
WAYFINDER AI is a modular full-stack AI-powered travel planning and management platform designed initially for Indian destinations with worldwide extensibility.

```text
React + Vite Frontend (SPA)
        │  REST / JSON (JWT Bearer + Refresh Token)
        ▼
FastAPI Backend (backend/app/)
  ├── core/        config, database, security, dependencies, exceptions, rate_limit
  ├── models/      SQLAlchemy 2.x ORM models (PostgreSQL in prod/dev, SQLite in tests)
  ├── schemas/     Pydantic v2 request/response & AI structured output schemas
  ├── services/    Business logic, AI provider, weather, routing, uploads
  ├── routers/     REST API route handlers
  └── tests/       Pytest + FastAPI TestClient suite (isolated SQLite DB)
        │
        ▼
Neon PostgreSQL Database (managed via Alembic migrations)
```

## Planned Database Schema
- **Auth & Users:** `users`, `user_preferences`, `refresh_tokens`
- **Geography & Destinations:** `countries`, `states`, `cities`, `destinations`, `destination_images`
- **Trips & Planning:** `trips`, `trip_destinations`, `itinerary_days`, `itinerary_items`
- **Budget:** `expenses` (strict `Numeric(12, 2)` / `Decimal`)
- **Discovery & Social:** `saved_destinations`, `reviews`, `reports`
- **Collaboration:** `trip_collaborators`, `trip_invitations`, `trip_votes`, `trip_comments`
- **AI & Content:** `chat_messages`, `travel_memories`, `notifications`

## Key Architectural Decisions
1. **Authentication & RBAC:** Argon2 (`pwdlib`) password hashing; short-lived JWT access tokens (`type="access"`) + database-tracked refresh tokens (`type="refresh"`, hashed `jti`, rotation & revocation on logout/reuse). Role-based access (`user`, `admin`) enforced via FastAPI dependencies (`get_current_user`, `require_admin`).
2. **Money Precision:** All currency amounts use SQLAlchemy `Numeric(10/12, 2)` and Python `Decimal` — never floats.
3. **UTC Timestamps:** All `DateTime` columns store UTC timestamps via `timezone.utc`.
4. **AI Provider Abstraction:** `services/ai_service.py` defines a pluggable provider layer supporting Gemini/OpenAI API keys via `.env` plus strict Pydantic validation of structured JSON outputs and honest, clearly-labeled rule-based fallback when no external LLM key is configured.
5. **Maps & Weather:** Supports open-source Leaflet + OpenStreetMap + OSRM routing and Open-Meteo weather out of the box (free, no secret keys required) alongside optional Google Maps / Mapbox / OpenWeather providers via environment variables.
6. **File Uploads:** Travel journal photos validated by MIME type, magic bytes, and size limit, stored outside public code paths with UUID filenames and served through an authenticated endpoint.
7. **Migrations:** Every schema change uses Alembic migrations; existing data is never dropped or wiped. The application connects to PostgreSQL with psycopg and supports Neon SSL URLs.
