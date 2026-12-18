# Deploying KubeOps (Full Stack + DevOps Tooling) on Render

`render.yaml` at the repository root configures:
1. **`kubeops-db`**: Render PostgreSQL (Free plan).
2. **`kubeops-backend`**: Docker-based Web Service (`docker/render-backend.Dockerfile`) containing **Django + Gunicorn + WhiteNoise + Terraform CLI (`1.9.8`) + Ansible + OpenSSH**, plus all playbooks and manifests under `/app/infrastructure/` and `/app/monitoring/`.
3. **`kubeops-frontend`**: React + Vite Static Site.

> **Important Architectural Note:** Render Web Services cannot run a local Docker daemon (`dockerd`), K3s cluster, or Nagios server *inside* the Render container. Instead, **Terraform** on Render provisions your **AWS EC2 Ubuntu instance**, **Ansible** on Render configures Docker/K3s/NRPE on that EC2 instance over SSH, and **Kubernetes / Docker / Puppet / Nagios** integrations connect remotely to your EC2 / external endpoints.

---

## Environment Variables to Fill In on `kubeops-backend`

| Variable | Value / How to Get It |
|---|---|
| `CORS_ALLOWED_ORIGINS` | Exact frontend URL, e.g. `https://kubeops-frontend.onrender.com` (no trailing `/`) |
| `DJANGO_SUPERUSER_USERNAME` | e.g. `Adminportal` |
| `DJANGO_SUPERUSER_EMAIL` | e.g. `admin@kubeops.local` |
| `DJANGO_SUPERUSER_PASSWORD` | Your strong admin password |
| `AWS_REGION` | `us-east-1` (default) or your preferred AWS region |
| `AWS_ACCESS_KEY_ID` | IAM user Access Key ID from AWS Console |
| `AWS_SECRET_ACCESS_KEY` | IAM user Secret Access Key from AWS Console |
| `SSH_PRIVATE_KEY_B64` | Base64-encoded `.pem` file (PowerShell: `[Convert]::ToBase64String([IO.File]::ReadAllBytes("C:\path\to\kubeops.pem"))`) |
| `KUBECONFIG_B64` | Base64-encoded K3s `k3s.yaml` (after K3s is installed on EC2 and `127.0.0.1` is replaced with EC2 Public IP) |
| `PUPPETDB_URL` | Optional URL to your PuppetDB server (e.g. `https://...`) |
| `DOCKER_HOST` | Optional remote Docker endpoint (e.g. `tcp://<EC2_IP>:2375` if secured/tunneled) |
| `NAGIOS_STATUS_DAT_PATH` | Optional path to `status.dat` if mounted/synced |

---

## Environment Variables on `kubeops-frontend`
- `VITE_API_BASE_URL` = `https://<your-exact-backend-name>.onrender.com/api`
*(After changing `VITE_API_BASE_URL`, click **Manual Deploy → Clear build cache & deploy** on `kubeops-frontend`.)*
