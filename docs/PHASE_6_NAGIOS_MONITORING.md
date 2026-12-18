# Phase 6 – Nagios Core Monitoring

## Architecture & Independence
Nagios Core runs independently (either on the EC2 host or in a local Docker container via `monitoring/nagios/docker-compose.nagios.yml`) so monitoring continues even if the KubeOps Django/React app is unavailable.

## Monitored Checks (`monitoring/nagios/objects/kubeops_services.cfg`)
- **Host Availability** (`PING`)
- **SSH Service** (`check_ssh`)
- **CPU Load** (`check_nrpe!check_load`)
- **Memory & Processes** (`check_nrpe!check_mem`)
- **Disk Utilization** (`check_nrpe!check_disk`)
- **Docker Daemon** (`check_nrpe!check_docker`)
- **K3s Server** (`check_nrpe!check_k3s`)
- **K3s Sample App HTTP** (`check_http_healthz!30080!/healthz`)

## Connecting Nagios to KubeOps Backend
Set `NAGIOS_STATUS_DAT_PATH` in `.env` to your Nagios `status.dat` path (e.g., mounted from the `nagios_var` volume). Clicking **Sync Nagios Status** on the **Monitoring** page parses real host/service states into MySQL and creates `Incident` records for any `CRITICAL` failures.
