FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TERRAFORM_VERSION=1.9.8

WORKDIR /app

# Install system dependencies, OpenSSH client, and Terraform CLI
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    unzip \
    ca-certificates \
    openssh-client \
    git \
    && curl -fsSL "https://releases.hashicorp.com/terraform/${TERRAFORM_VERSION}/terraform_${TERRAFORM_VERSION}_linux_amd64.zip" -o /tmp/terraform.zip \
    && unzip /tmp/terraform.zip -d /usr/local/bin \
    && rm -f /tmp/terraform.zip \
    && rm -rf /var/lib/apt/lists/*

# Install Python backend dependencies + Ansible
COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --no-cache-dir -r /app/backend/requirements.txt ansible-core>=2.17,<2.19

# Copy backend, IaC definitions, and monitoring configs
COPY backend/ /app/backend/
COPY infrastructure/ /app/infrastructure/
COPY monitoring/ /app/monitoring/

RUN sed -i 's/\r$//' /app/backend/render_start.sh \
    && chmod +x /app/backend/render_start.sh \
    && cd /app/backend \
    && DB_ENGINE=sqlite DJANGO_SECRET_KEY=build-only-key python manage.py collectstatic --noinput

# Create non-root user and ensure writable directories for Terraform workspaces & staticfiles
RUN addgroup --system kubeops && adduser --system --ingroup kubeops kubeops \
    && mkdir -p /app/backend/terraform_workspaces \
    && chown -R kubeops:kubeops /app

USER kubeops

EXPOSE 10000

CMD ["/app/backend/render_start.sh"]
