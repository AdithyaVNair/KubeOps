# KubeOps REST API Reference

All endpoints (except `/api/accounts/login/` and `/api/accounts/token/refresh/`) require `Authorization: Bearer <jwt_access_token>`.

## Roles (RBAC)
- **`ADMIN`**: Full access including user creation (`/api/accounts/users/`).
- **`DEVOPS`**: Read + infrastructure-mutating actions (Terraform, EC2 sync, Ansible, Puppet sync, Docker actions, K3s deploy/scale/pod-delete, Nagios sync, Recovery execution).
- **`VIEWER`**: Read-only access across all dashboards, inventory, logs, and incidents.

## Endpoints

| Module | Method | Endpoint | Permission | Description |
|---|---|---|---|---|
| Accounts | `POST` | `/api/accounts/login/` | AllowAny | Obtain JWT access/refresh tokens + user profile |
| Accounts | `GET` | `/api/accounts/me/` | Viewer+ | Get current authenticated user |
| Accounts | `GET/POST` | `/api/accounts/users/` | Admin | List or create RBAC users |
| Dashboard | `GET` | `/api/dashboard/overview/` | Viewer+ | Real MySQL counts & integration availability |
| Infrastructure | `GET` | `/api/infrastructure/instances/` | Viewer+ | List synced EC2 instances |
| Infrastructure | `POST` | `/api/infrastructure/sync/` | DevOps+ | Query AWS EC2 via `boto3` and sync MySQL |
| Terraform | `GET` | `/api/terraform/preflight/` | Viewer+ | CLI, AWS cred status & hourly cost estimates |
| Terraform | `GET` | `/api/terraform/jobs/` | Viewer+ | List Terraform execution history |
| Terraform | `POST` | `/api/terraform/init/` | DevOps+ | Run `terraform init` in isolated workspace |
| Terraform | `POST` | `/api/terraform/plan/` | DevOps+ | Run `terraform plan` with validated variables |
| Terraform | `POST` | `/api/terraform/apply/` | DevOps+ | Run `terraform apply` (requires `confirm_billable=true`) |
| Terraform | `POST` | `/api/terraform/destroy/` | DevOps+ | Run `terraform destroy` (requires `confirm_destroy=true`) |
| Ansible | `GET` | `/api/ansible/playbooks/` | Viewer+ | List allowlisted playbooks & CLI/SSH preflight |
| Ansible | `GET` | `/api/ansible/jobs/` | Viewer+ | List Ansible execution history |
| Ansible | `POST` | `/api/ansible/execute/` | DevOps+ | Execute allowlisted playbook on target IP |
| Puppet | `GET` | `/api/puppet/nodes/` | Viewer+ | List managed Puppet nodes |
| Puppet | `POST` | `/api/puppet/sync/` | DevOps+ | Sync node compliance from PuppetDB |
| Containers | `GET` | `/api/containers/` | Viewer+ | List Docker containers & images |
| Containers | `GET` | `/api/containers/<id>/logs/` | Viewer+ | Stream container logs |
| Containers | `POST` | `/api/containers/<id>/action/` | DevOps+ | Execute `start`, `stop`, or `restart` |
| Containers | `POST` | `/api/containers/build-sample/` | DevOps+ | Build `kubeops-sample-app:<tag>` |
| Kubernetes | `GET` | `/api/kubernetes/overview/` | Viewer+ | Live K3s nodes, namespaces, deployments, services, pods |
| Kubernetes | `POST` | `/api/kubernetes/deployments/` | DevOps+ | Deploy/patch workload with probes & limits |
| Kubernetes | `POST` | `/api/kubernetes/scale/` | DevOps+ | Scale deployment replicas (`1–10`) |
| Kubernetes | `POST` | `/api/kubernetes/pods/<ns>/<name>/delete/` | DevOps+ | Delete pod to demonstrate K8s self-healing |
| Kubernetes | `GET` | `/api/kubernetes/pods/<ns>/<name>/logs/` | Viewer+ | Stream pod logs |
| Monitoring | `GET` | `/api/monitoring/hosts/` | Viewer+ | List Nagios monitored hosts |
| Monitoring | `GET` | `/api/monitoring/services/` | Viewer+ | List Nagios monitored services |
| Monitoring | `POST` | `/api/monitoring/sync/` | DevOps+ | Parse Nagios `status.dat` & open CRITICAL incidents |
| Recovery | `GET` | `/api/recovery/incidents/` | Viewer+ | List incidents, recovery actions & policies |
| Recovery | `POST` | `/api/recovery/scan-k8s/` | DevOps+ | Scan K3s for degraded deployments |
| Recovery | `POST` | `/api/recovery/execute/` | DevOps+ | Execute predefined recovery policy |
| Deployments | `GET` | `/api/deployments/` | Viewer+ | List deployment history |
| Audit Logs | `GET` | `/api/audit-logs/` | Viewer+ | List immutable security & operation audit trail |
