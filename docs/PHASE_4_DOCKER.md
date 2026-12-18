# Phase 4 – Docker Containerization

## Containerized Components
- **`docker/backend.Dockerfile`**: Python 3.12-slim + Gunicorn serving Django REST API as non-root user `kubeops`.
- **`docker/frontend.Dockerfile` + `docker/nginx.conf`**: Multi-stage Node 22 build -> Nginx 1.27 Alpine serving React SPA and proxying `/api/` to `backend:8000`.
- **`docker/sample-app/`**: Lightweight Python microservice (`kubeops-sample-app`) exposing `/` and `/healthz` on port `8080` for K3s and Nagios demonstrations.

## Local Development with Docker Compose
```bash
# Start full local stack (MySQL + Django + React + Sample App)
docker compose up --build -d

# Run Django migrations inside backend container
docker compose exec backend python manage.py migrate
```
*Note: Ensure `.env` exists at the repository root (copied from `.env.example`) and never bake secrets into images.*
