#!/usr/bin/env bash
set -euo pipefail

# Materialize optional base64-encoded secrets from Render env vars to /tmp (chmod 600)
if [ -n "${SSH_PRIVATE_KEY_B64:-}" ]; then
  echo "$SSH_PRIVATE_KEY_B64" | base64 -d > /tmp/kubeops_ssh_key.pem
  chmod 600 /tmp/kubeops_ssh_key.pem
  export SSH_PRIVATE_KEY_PATH="/tmp/kubeops_ssh_key.pem"
fi

if [ -n "${KUBECONFIG_B64:-}" ]; then
  echo "$KUBECONFIG_B64" | base64 -d > /tmp/kubeops_kubeconfig.yaml
  chmod 600 /tmp/kubeops_kubeconfig.yaml
  export KUBECONFIG_PATH="/tmp/kubeops_kubeconfig.yaml"
fi

cd /app/backend
python manage.py migrate --noinput
python manage.py ensure_admin
exec gunicorn config.wsgi:application --bind "0.0.0.0:${PORT:-10000}" --workers 2
