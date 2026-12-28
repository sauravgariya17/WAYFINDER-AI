# WAYFINDER AI — Next Steps

All core Phases 1–15 are implemented in both backend and frontend with passing automated tests and production frontend build.

Remaining optional polish & deployment items:

1. **Optional API Keys:** Add `GEMINI_API_KEY` or `OPENAI_API_KEY` to `backend/.env` to switch AI Trip Architect and Assistant from the deterministic catalog-grounded planner to live generative LLMs. (Weather and routing already work out-of-the-box via free Open-Meteo & OSRM.)
2. **Promote Admin Account:** Promote the intended user in Neon PostgreSQL to `role = 'admin'` to access `/admin` and destination creation routes.
3. **Interactive QA Walkthrough:** Run backend & frontend locally and test end-to-end flows in the browser (register/login, explore, create trip, AI generate, edit/reorder itinerary, route map, budget expenses, weather, chat, group invite, journal photo upload).
4. **Admin Destination CRUD UI:** Add a destinations management tab inside `AdminPage.jsx` wired to `POST/PUT/DELETE /destinations/`.
5. **Email Password Reset (Optional):** Add SMTP configuration + signed reset token flow once email credentials are provided.
6. **Frontend Performance:** Review route-level chunks after deployment; route-level `React.lazy()` code-splitting is implemented.
7. **Deployment:** Set the Neon `DATABASE_URL`, JWT secret, frontend API URL, and CORS origin in the deployment environment. Existing data in the former MySQL database has not been copied to Neon.
