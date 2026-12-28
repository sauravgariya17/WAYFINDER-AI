# WAYFINDER AI — API Documentation

Interactive OpenAPI docs are available when the backend runs at `http://127.0.0.1:8000/docs` and `/redoc`.

## System
| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/` | Public | API welcome & version |
| GET | `/health` | Public | DB ping health check (503 if disconnected) |

## Authentication (`/auth`)
| Method | Path | Auth | Description |
|---|---|---|---|
| POST | `/auth/register` | Public | Register account (Argon2, normalized email, default preferences) |
| POST | `/auth/login` | Public | Issue access + rotating refresh JWT pair |
| POST | `/auth/refresh` | Public | Rotate refresh token (with reuse detection) |
| POST | `/auth/logout` | Optional Bearer | Revoke refresh token or all devices |
| GET/PUT | `/auth/me` | Bearer | View or update profile |
| POST | `/auth/change-password` | Bearer | Change password and revoke all active refresh tokens |
| GET/PUT | `/auth/preferences` | Bearer | View or update travel preferences |
| DELETE | `/auth/me` | Bearer | Soft-deactivate account (password required) |

## Geography & Destinations
| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/countries/`, `/countries/{id}` | Public | List/get countries |
| POST/PUT/DELETE | `/countries/...` | Admin | Manage countries |
| GET | `/states/`, `/states/{id}` | Public | List/filter states |
| POST/PUT/DELETE | `/states/...` | Admin | Manage states |
| GET | `/cities/`, `/cities/{id}` | Public | List/filter cities |
| POST/PUT/DELETE | `/cities/...` | Admin | Manage cities |
| GET | `/destinations/` | Public | Search, filter, sort, paginate destinations |
| GET | `/destinations/categories`, `/featured`, `/hidden-gems`, `/nearby` | Public | Discovery endpoints |
| GET | `/destinations/{id}`, `/destinations/{id}/nearby` | Public | Details + Haversine nearby attractions |
| POST/PUT/DELETE | `/destinations/...` | Admin | Manage destinations & images |

## Trips & Itinerary (`/trips`)
| Method | Path | Auth | Description |
|---|---|---|---|
| GET/POST | `/trips/` | Bearer | List accessible trips / create trip |
| GET/PUT/DELETE | `/trips/{id}` | Owner/Editor/Viewer | View, edit, delete (owner only) |
| POST | `/trips/{id}/duplicate` | Viewer+ | Clone trip, stops, and itinerary |
| POST/DELETE | `/trips/{id}/destinations` | Editor+ | Add/remove catalog or custom stops |
| GET | `/trips/{id}/itinerary` | Viewer+ | Day-wise itinerary + totals + overlap warnings |
| POST/PUT/DELETE | `/trips/{id}/itinerary/...` | Editor+ | Add/edit/delete/reorder activities |

## Budget (`/trips/{id}/expenses`)
| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/trips/{id}/expenses/` | Viewer+ | List trip expenses |
| GET | `/trips/{id}/expenses/summary` | Viewer+ | Decimal category & estimated-vs-actual summary |
| POST/PUT/DELETE | `/trips/{id}/expenses/...` | Editor+ | CRUD expenses with optional equal group splits |
| POST | `/trips/{id}/expenses/{eid}/splits/{sid}/settle` | Editor+ | Toggle split settlement |

## AI, Weather, Routes & Utilities
| Method | Path | Auth | Description |
|---|---|---|---|
| POST | `/ai/generate-itinerary` | Bearer | Pydantic-validated structured AI itinerary |
| POST | `/ai/surprise-me` | Public | Adventure & What-If destination picker |
| POST | `/ai/chat` | Bearer | Conversational assistant with trip context |
| GET | `/ai/chat/sessions`, `/ai/chat/history` | Bearer | Persistent conversation history |
| GET | `/weather` | Public | Live weather & 7-day forecast (OpenWeather / Open-Meteo) |
| POST | `/routes/calculate` | Public | Multi-stop routing + optimization (OSRM / Mapbox / estimate) |
| GET | `/routes/trip/{id}` | Viewer+ | Route across a trip's stops |
| GET | `/currency/rates` | Public | Live FX rates |

## Social, Collaboration, Journal & Admin
- `/saved-destinations` (GET/POST/DELETE — Bearer)
- `/reviews/destination/{id}` (GET — Public), `/reviews` (POST/PUT/DELETE — Bearer)
- `/reports` (POST — Bearer)
- `/trips/{id}/collaborators`, `/trips/{id}/invitations`, `/invitations/me`, `/invitations/{id}/respond`, `/trips/{id}/votes`, `/trips/{id}/comments` (Bearer + strict trip RBAC)
- `/journal/` (GET/POST multipart with magic-byte check/DELETE — Bearer), `/journal/{id}/photo` (owner-only FileResponse)
- `/admin/stats`, `/admin/users`, `/admin/reviews`, `/admin/reports` (Admin only)
