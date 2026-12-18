# Phase 7 – Self-Healing & Recovery Engine

## Controlled Recovery Workflow
1. **Detection:** Nagios (`POST /api/monitoring/sync/`) or Kubernetes health scan (`POST /api/recovery/scan-k8s/`) records an `OPEN` `Incident` in MySQL.
2. **Authorization:** Only `ADMIN` or `DEVOPS` users can initiate recovery (`POST /api/recovery/execute/`).
3. **Predefined Policies:**
   - `recreate_failed_pods`: Deletes failed pods so K3s ReplicaSet schedules healthy replacements.
   - `restart_k8s_deployment`: Triggers a zero-downtime rolling restart on the affected Deployment.
   - `verify_nagios_health`: Re-syncs Nagios `status.dat` to confirm service recovery.
4. **Auditability:** Every action is persisted to `RecoveryAction` and `AuditLog`. Application-level issues never trigger full EC2 instance reboots.
