# Deploying KubeOps (Frontend + Backend) on Render

`render.yaml` at the repository root configures:
1. **`kubeops-db`**: Render PostgreSQL (Free plan).
2. **`kubeops-backend`**: Django REST API + Gunicorn + WhiteNoise.
3. **`kubeops-frontend`**: React + Vite Static Site.

> **Note:** Render Web Services do not have a local Docker socket or AWS/K3s/Nagios installed unless you connect external targets via `.env` (AWS credentials, K3s `KUBECONFIG_PATH`, etc.). Unconfigured integrations will display `unavailable` honestly.

---

## Method 1: One-Click Blueprint (`render.yaml`)
1. Push your latest code to GitHub (`git add . && git commit -m "Add Render config" && git push origin main`).
2. In **Render Dashboard → New → Blueprint**, select your `AdithyaVNair/KubeOps` repository.
3. Render detects `render.yaml` and prompts for the `sync: false` variables:
   - On **`kubeops-backend`**:
     - `CORS_ALLOWED_ORIGINS`: `https://kubeops-frontend.onrender.com` *(replace with your actual frontend URL after creation)*
     - `DJANGO_SUPERUSER_USERNAME`: `Adminportal` *(or your chosen admin username)*
     - `DJANGO_SUPERUSER_EMAIL`: `admin@kubeops.local`
     - `DJANGO_SUPERUSER_PASSWORD`: `<your-strong-password>`
   - On **`kubeops-frontend`**:
     - `VITE_API_BASE_URL`: `https://kubeops-backend.onrender.com/api` *(replace with your actual backend URL)*

---

## Method 2: Manual Setup (Exact Form Values)

### A. Backend Web Service (`kubeops-backend`)
- **Language / Runtime:** `Python 3`
- **Root Directory:** `backend`
- **Build Command:** `pip install -r requirements.txt && python manage.py collectstatic --noinput`
- **Start Command:** `python manage.py migrate --noinput && python manage.py ensure_admin && gunicorn config.wsgi:application --bind 0.0.0.0:$PORT`
- **Environment Variables:**
  - `PYTHON_VERSION` = `3.12.7`
  - `DJANGO_SECRET_KEY` = `<random-long-string>`
  - `DJANGO_DEBUG` = `False`
  - `DATABASE_URL` = `<Internal Database URL from Render PostgreSQL>`
  - `CORS_ALLOWED_ORIGINS` = `https://<your-frontend-name>.onrender.com`
  - `DJANGO_SUPERUSER_USERNAME` = `Adminportal`
  - `DJANGO_SUPERUSER_EMAIL` = `admin@kubeops.local`
  - `DJANGO_SUPERUSER_PASSWORD` = `<your-strong-password>`

### B. Frontend Static Site (`kubeops-frontend`)
- **Root Directory:** `frontend`
- **Build Command:** `npm install && npm run build`
- **Publish Directory:** `dist`
- **Rewrite Rule (Redirects/Rewrites tab):**
  - Source: `/*` → Destination: `/index.html` → Action: `Rewrite`
- **Environment Variables:**
  - `VITE_API_BASE_URL` = `https://<your-backend-name>.onrender.com/api`
