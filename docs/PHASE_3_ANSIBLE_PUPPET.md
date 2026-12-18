# Phase 3 – Configuration Automation (Ansible & Puppet)

## Responsibility Separation
- **Ansible** (`infrastructure/ansible/`): Imperative, SSH-based one-time bootstrapping and orchestration (`ubuntu_init`, `docker`, `k3s_node`, `nagios_nrpe`, `app_dependencies`).
- **Puppet** (`infrastructure/puppet/`): Continuous desired-state enforcement (`kubeops_baseline` module enforcing packages, `/etc/docker/daemon.json`, `docker.service`, and `nagios-nrpe-server`).

## Executing Ansible
- **On Linux / WSL2 (Recommended for Windows):**
  ```bash
  cd infrastructure/ansible
  cp inventory/hosts.ini.example inventory/hosts.ini
  # Add your EC2 Public IP and SSH .pem path
  ansible-playbook -i inventory/hosts.ini playbooks/site.yml
  ```
- **From KubeOps Dashboard:** Set `SSH_PRIVATE_KEY_PATH` in `.env` and run the Django backend inside WSL2 or a Linux container so `ansible-playbook` is on `PATH`.

## Running Puppet Without an Extra Paid EC2 Instance
- **Local Puppet Server / PuppetDB (Docker):** Run Puppet Server locally or apply manifests masterlessly on the EC2 node:
  ```bash
  # On EC2 node (masterless desired-state enforcement):
  sudo puppet apply --modulepath=/opt/kubeops/puppet/modules /opt/kubeops/puppet/manifests/site.pp
  ```
- If running PuppetDB locally, set `PUPPETDB_URL=http://localhost:8080` in `.env` to enable live node sync on the **Puppet** page.
