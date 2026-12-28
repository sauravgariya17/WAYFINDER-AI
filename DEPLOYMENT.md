# Deployment

## Docker Compose with Neon

The FastAPI and React containers use Neon PostgreSQL as an external database. Compose does not launch a local database container. The backend runs Alembic migrations at startup and stores journal photos in a persistent local Docker volume.

1. Create a Neon project and database, then copy the connection string from the Neon dashboard.
2. Copy `.env.deploy.example` to `.env` in the repository root.
3. Set `DATABASE_URL` to the Neon pooled connection string using the `postgresql+psycopg://` prefix and `sslmode=require`. Set `MIGRATION_DATABASE_URL` to the direct connection string with the same SQLAlchemy prefix for Alembic. URL-encode special characters in the username or password if needed.
4. Replace `JWT_SECRET_KEY` with a unique random value of at least 32 characters.
5. Set `VITE_API_BASE_URL` to the API origin reachable by the browser and `CORS_ORIGINS` to the exact frontend origin. The example values are for local Docker use; use HTTPS public origins for a hosted deployment.
6. Start the services from the repository root:

   ```sh
   docker compose up --build -d
   ```

7. Check service status and backend health:

   ```sh
   docker compose ps
   docker compose logs -f backend
   ```

   The API health endpoint is `/health`. With the example settings, open `http://localhost:8080`.

8. Load sample destinations once if the Neon database is new:

   ```sh
   docker compose exec backend python -m app.seed
   ```

To stop services while keeping journal photos:

```sh
docker compose down
```

Neon manages database persistence and backups according to the selected plan. Back up the `journal_uploads` volume before moving hosts. `docker compose down -v` deletes that local upload volume.

## Managed hosting

The backend image is defined in `backend/Dockerfile`; the static frontend image is defined in `frontend/Dockerfile`. Configure the host to build each service from its Dockerfile. Set environment variables from `.env.deploy.example` in the host’s secret/configuration settings; do not upload `.env` to source control. Use a Neon PostgreSQL URL as `DATABASE_URL`. Persist `/app/uploads` if journal photos must survive backend restarts. Run `alembic upgrade head` as a release/pre-deploy command if the host does not use the backend image startup command.

Build the frontend with `VITE_API_BASE_URL` set to the public backend URL because Vite embeds it into the static bundle at build time. Configure `CORS_ORIGINS` to the exact frontend origin. `DATABASE_URL` and `JWT_SECRET_KEY` are required backend settings. AI, weather, and alternate map provider keys are optional.
