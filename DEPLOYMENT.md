# Deployment

## Docker Compose deployment

The repository includes production containers for the FastAPI API and React SPA, a MySQL 8.4 service, database migrations on backend startup, and persistent volumes for the database and journal photos.

1. Install Docker Desktop or Docker Engine with the Compose plugin.
2. Copy `.env.deploy.example` to `.env` in the repository root.
3. Replace both database passwords and `JWT_SECRET_KEY` with unique random values. Keep database passwords URL-safe (`A-Z`, `a-z`, `0-9`, `_`, `-`) because Compose builds `DATABASE_URL` from them.
4. Set `VITE_API_BASE_URL` to the public API URL, including `https://` in production. Set `CORS_ORIGINS` to the exact public frontend origin, without a trailing slash. If the frontend and API share a domain, configure the reverse proxy to route API requests to the backend and set the corresponding API URL.
5. Start the services from the repository root:

   ```sh
   docker compose up --build -d
   ```

6. Check service status and backend health:

   ```sh
   docker compose ps
   docker compose logs -f backend
   ```

   The API health endpoint is `/health`. Open the frontend at the configured frontend host and port (`http://localhost:8080` for the example settings).

7. Load sample destinations once, if needed:

   ```sh
   docker compose exec backend python -m app.seed
   ```

To stop services while keeping database and uploaded photos:

```sh
docker compose down
```

Back up the `mysql_data` and `journal_uploads` volumes before upgrades or moving hosts. `docker compose down -v` deletes both volumes and their contents.

## Managed hosting

The backend image is defined in `backend/Dockerfile`; the static frontend image is defined in `frontend/Dockerfile`. Configure the host to build from the repository root with the appropriate Dockerfile. Provide a managed MySQL database and persist `/app/uploads` on the backend if journal photos must survive restarts. Set the environment variables from `.env.deploy.example` in the host’s secret/configuration settings; do not upload `.env` to source control. Run `alembic upgrade head` as a release/pre-deploy command if the host does not use the backend image startup command.

Build the frontend with `VITE_API_BASE_URL` set to the public backend URL because Vite embeds it into the static bundle at build time. Configure `CORS_ORIGINS` to the exact frontend origin. `DATABASE_URL` and `JWT_SECRET_KEY` are required backend settings. AI, weather, and alternate map provider keys are optional.
