# WAYFINDER AI — Next Steps

All core Phases 1–15 are implemented in both backend and frontend with passing automated tests and production frontend build.

Remaining optional polish & deployment items:

1. **Optional API Keys:** Add `GEMINI_API_KEY` or `OPENAI_API_KEY` to `backend/.env` to switch AI Trip Architect and Assistant from the deterministic catalog-grounded planner to live generative LLMs. (Weather and routing already work out-of-the-box via free Open-Meteo & OSRM.)
2. **Promote Admin Account:** Promote your existing user in MySQL to `role = 'admin'` to access `/admin` and destination creation routes.
3. **Interactive QA Walkthrough:** Run backend & frontend locally and test end-to-end flows in the browser (register/login, explore, create trip, AI generate, edit/reorder itinerary, route map, budget expenses, weather, chat, group invite, journal photo upload).
4. **Admin Destination CRUD UI:** Add a destinations management tab inside `AdminPage.jsx` wired to `POST/PUT/DELETE /destinations/`.
5. **Email Password Reset (Optional):** Add SMTP configuration + signed reset token flow once email credentials are provided.
6. **Frontend Performance:** Add route-level `React.lazy()` code-splitting to bring the main bundle under 500 kB.
7. **Deployment:** Add `Dockerfile`s / `docker-compose.yml` or cloud deployment configs (Render/Railway + Vercel) and commit staged work to git.
