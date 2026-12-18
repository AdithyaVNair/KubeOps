# KubeOps Interview & End-to-End Demonstration Guide

## 1. Local Control Plane Startup
1. Start MySQL: `docker compose up -d mysql`
2. Run Django migrations & start API: `cd backend && .\.venv\Scripts\python.exe manage.py migrate && .\.venv\Scripts\python.exe manage.py runserver`
3. Start React frontend: `cd frontend && npm run dev`
4. Sign in at `http://localhost:5173`.

## 2. End-to-End DevOps Workflow Walkthrough
1. **Provision (Terraform + AWS):**
   - Open **Terraform**, review the Free-Tier/cost estimate, enter your restricted IP CIDR (`/32`), run **Init → Plan → Apply** (with confirmation).
   - Open **Infrastructure**, click **Sync from AWS EC2** to verify the live EC2 instance synced via `boto3` into MySQL.
2. **Configure (Ansible & Puppet):**
   - Open **Ansible**, run `full_bootstrap` (`site.yml`) against the EC2 IP to install Docker, K3s, and Nagios NRPE.
   - Explain separation of concerns: Ansible handles imperative bootstrapping; **Puppet** (`infrastructure/puppet/`) enforces continuous desired state (packages, `/etc/docker/daemon.json`, services).
3. **Containerize (Docker):**
   - Open **Containers**, build `kubeops-sample-app:1.0.0` from `docker/sample-app/`, inspect running containers and logs.
4. **Orchestrate & Self-Heal (K3s):**
   - Open **Kubernetes**, deploy `kubeops-sample-app` with `replicas: 2` (with `/healthz` liveness/readiness probes and CPU/memory limits).
   - Click **Delete Pod** on one replica and refresh to demonstrate K3s ReplicaSet automatically recreating the pod.
5. **Monitor & Recover (Nagios + Recovery Engine):**
   - Open **Monitoring**, sync Nagios `status.dat` to inspect `OK`/`WARNING`/`CRITICAL` checks.
   - Open **Incidents & Recovery**, scan K3s or pick a Nagios `CRITICAL` incident, and execute `recreate_failed_pods` or `restart_k8s_deployment`—showing RBAC enforcement and full `AuditLog` traceability.
6. **Cleanup (Cost Safety):**
   - Return to **Terraform** and run **Destroy** (with confirmation) when finished.
