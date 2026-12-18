# KubeOps – Automated Kubernetes Infrastructure & Self-Healing Platform

**Automate → Provision → Configure → Deploy → Monitor → Recover**

KubeOps is a modular, security-focused DevOps orchestration and self-healing platform built with **React + Axios**, **Django REST Framework**, **MySQL**, **Terraform**, **Ansible**, **Puppet**, **Docker**, **Kubernetes (K3s)**, **Nagios Core**, and **GitHub Actions**.

---

## Architecture Overview

```text
React Frontend (Axios + JWT)
        ↓
Django REST Framework (RBAC: ADMIN / DEVOPS / VIEWER + Audit Logs)
        ↓
Automation & Orchestration Layer (MySQL Persistent State)
  ├── Terraform (Isolated Workspaces → AWS EC2 + Restricted SG)
  ├── boto3 (AWS EC2 Inventory Sync)
  ├── Ansible (SSH Bootstrapping: Ubuntu, Docker, K3s, NRPE)
  ├── Puppet (Desired-State Enforcement + PuppetDB Sync)
  ├── Docker SDK (Container Lifecycle, Logs, Sample App Build)
  ├── Kubernetes Client (K3s Deployments, Scaling, Pod Self-Healing)
  ├── Nagios Core (status.dat Parser + Incident Creation)
  └── Recovery Engine (Predefined, Authorized Remediation Policies)
```

---

## Repository Structure

```text
kubeops/
├── frontend/               # React + TypeScript + Axios control-center UI
├── backend/                # Django + DRF modular apps & MySQL models
├── infrastructure/
│   ├── terraform/          # Cost-guarded single-node AWS EC2 + SG config
│   ├── ansible/            # Roles & playbooks (ubuntu_init, docker, k3s, nrpe)
│   ├── puppet/             # Desired-state manifests & kubeops_baseline module
│   └── kubernetes/         # K3s Namespace, ConfigMap, Deployment (probes), Service
├── monitoring/nagios/      # Nagios Core host/service/NRPE configs & Compose
├── docker/                 # Dockerfiles (backend, frontend, sample-app)
├── .github/workflows/      # GitHub Actions CI/CD pipeline
├── docs/                   # Phase setup guides, API reference & demo script
├── .env.example
├── docker-compose.yml
└── README.md
```

---

## Quick Start (Local Development)

1. Copy `.env.example` to `.env` and set `DJANGO_SECRET_KEY` and `DB_PASSWORD`.
2. Start MySQL 8.0: `docker compose up -d mysql`
3. Run backend migrations & server:
   ```powershell
   cd backend
   .\.venv\Scripts\python.exe manage.py migrate
   .\.venv\Scripts\python.exe manage.py createsuperuser
   .\.venv\Scripts\python.exe manage.py runserver
   ```
4. Start frontend:
   ```powershell
   cd frontend
   npm install
   npm run dev
   ```

## Documentation
- [Phase 1: Project Foundation](docs/PHASE_1_SETUP.md)
- [Phase 2: AWS & Terraform](docs/PHASE_2_AWS_TERRAFORM.md)
- [Phase 3: Ansible & Puppet](docs/PHASE_3_ANSIBLE_PUPPET.md)
- [Phase 4: Docker Containerization](docs/PHASE_4_DOCKER.md)
- [Phase 5: Kubernetes (K3s)](docs/PHASE_5_KUBERNETES_K3S.md)
- [Phase 6: Nagios Monitoring](docs/PHASE_6_NAGIOS_MONITORING.md)
- [Phase 7: Self-Healing & Recovery](docs/PHASE_7_SELF_HEALING_RECOVERY.md)
- [REST API Reference](docs/API_REFERENCE.md)
- [Interview Demo Guide](docs/INTERVIEW_DEMO_GUIDE.md)
