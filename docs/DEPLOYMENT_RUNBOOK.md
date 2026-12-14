# Deployment Runbook

## Deploy
```cmd
docker compose up --build -d
docker compose ps
```

## Verify
- `http://localhost:8000/health` returns service status.
- `http://localhost:8000/docs` shows API documentation.
- `http://localhost:8501` shows the dashboard.
- `docker compose logs -f simulator` shows sensor ingestion and prediction results.

## Troubleshoot
- Start Docker Desktop if Docker commands cannot connect.
- Inspect `docker compose logs -f api` if the API fails.
- Inspect `docker compose logs -f simulator` if readings do not arrive.
- Check ports 8000 and 8501 if services cannot bind.
- Confirm PostgreSQL health with `docker compose ps`.

## Stop
`docker compose down` stops services and preserves named volumes.
`docker compose down -v` deletes persisted demo data.
