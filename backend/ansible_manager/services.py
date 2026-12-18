import os
import re
import shutil
import subprocess
import threading
import time
from pathlib import Path
from django.conf import settings
from django.utils import timezone

from .models import AnsibleJob

ALLOWED_PLAYBOOKS = {
    'ubuntu_init': {
        'file': '01_ubuntu_init.yml',
        'name': 'Ubuntu Server Initialization',
        'description': 'Updates apt cache, installs base packages, sets timezone, creates /opt/kubeops.',
    },
    'docker_setup': {
        'file': '02_docker_setup.yml',
        'name': 'Docker Engine Setup',
        'description': 'Installs Docker & Compose v2, configures daemon.json, enables docker.service.',
    },
    'k3s_prereqs': {
        'file': '03_k3s_prereqs.yml',
        'name': 'Kubernetes (K3s) Node Setup',
        'description': 'Configures kernel modules, sysctl networking, and installs K3s single-node.',
    },
    'nagios_nrpe': {
        'file': '04_nagios_nrpe_agent.yml',
        'name': 'Nagios NRPE Agent Setup',
        'description': 'Installs nagios-nrpe-server & plugins and configures safe predefined checks.',
    },
    'app_dependencies': {
        'file': '05_app_dependencies.yml',
        'name': 'Application Dependencies',
        'description': 'Creates manifest directories and installs runtime utilities.',
    },
    'full_bootstrap': {
        'file': 'site.yml',
        'name': 'Full Node Bootstrap (All Playbooks)',
        'description': 'Runs all 5 bootstrap playbooks sequentially on the target node.',
    },
}


def get_ansible_dir() -> Path:
    configured = os.environ.get('ANSIBLE_DIR', '../infrastructure/ansible')
    p = Path(configured)
    if not p.is_absolute():
        p = (Path(settings.BASE_DIR) / p).resolve()
    return p


def is_ansible_installed() -> bool:
    return shutil.which('ansible-playbook') is not None


def is_ssh_key_configured() -> bool:
    key_path = os.environ.get('SSH_PRIVATE_KEY_PATH', '').strip()
    return bool(key_path and Path(key_path).exists())


def _parse_failed_count(output: str) -> int:
    matches = re.findall(r'failed=(\d+)', output or '')
    return sum(int(m) for m in matches)


def _run_ansible_subprocess(job_id: int, playbook_key: str, target_ip: str) -> None:
    job = AnsibleJob.objects.get(id=job_id)
    job.status = AnsibleJob.Status.RUNNING
    job.save(update_fields=['status'])

    ansible_dir = get_ansible_dir()
    playbook_file = ansible_dir / 'playbooks' / ALLOWED_PLAYBOOKS[playbook_key]['file']
    ssh_key = os.environ.get('SSH_PRIVATE_KEY_PATH', '').strip()

    cmd = [
        'ansible-playbook',
        '-i', f'{target_ip},',
        str(playbook_file),
        '-u', 'ubuntu',
    ]
    if ssh_key:
        cmd.extend(['--private-key', ssh_key])

    start_ts = time.monotonic()
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(ansible_dir),
            capture_output=True,
            text=True,
            timeout=900,
        )
        duration = round(time.monotonic() - start_ts, 2)
        combined = (proc.stdout or '') + ('\n' + proc.stderr if proc.stderr else '')
        job.output_logs = combined
        job.duration_seconds = duration
        job.failed_tasks_count = _parse_failed_count(combined)
        job.completed_at = timezone.now()
        job.status = AnsibleJob.Status.SUCCESS if proc.returncode == 0 else AnsibleJob.Status.FAILED
        job.save(update_fields=['output_logs', 'duration_seconds', 'failed_tasks_count', 'completed_at', 'status'])
    except FileNotFoundError:
        job.status = AnsibleJob.Status.FAILED
        job.duration_seconds = round(time.monotonic() - start_ts, 2)
        job.output_logs = 'ansible-playbook binary not found. On Windows, run backend inside WSL2 or Linux container.'
        job.completed_at = timezone.now()
        job.save(update_fields=['status', 'duration_seconds', 'output_logs', 'completed_at'])
    except subprocess.TimeoutExpired:
        job.status = AnsibleJob.Status.FAILED
        job.duration_seconds = round(time.monotonic() - start_ts, 2)
        job.output_logs = 'Ansible playbook execution timed out after 900 seconds.'
        job.completed_at = timezone.now()
        job.save(update_fields=['status', 'duration_seconds', 'output_logs', 'completed_at'])
    except Exception as exc:
        job.status = AnsibleJob.Status.FAILED
        job.duration_seconds = round(time.monotonic() - start_ts, 2)
        job.output_logs = str(exc)
        job.completed_at = timezone.now()
        job.save(update_fields=['status', 'duration_seconds', 'output_logs', 'completed_at'])


def launch_ansible_job(*, user, playbook_key: str, target_host: str, run_async: bool = True) -> AnsibleJob:
    if playbook_key not in ALLOWED_PLAYBOOKS:
        raise ValueError(f'Playbook "{playbook_key}" is not in the allowlist.')

    job = AnsibleJob.objects.create(
        playbook_name=ALLOWED_PLAYBOOKS[playbook_key]['file'],
        target_server=target_host,
        status=AnsibleJob.Status.PENDING,
        started_by=user,
    )

    if run_async:
        t = threading.Thread(
            target=_run_ansible_subprocess,
            args=(job.id, playbook_key, target_host),
            daemon=True,
        )
        t.start()
    else:
        _run_ansible_subprocess(job.id, playbook_key, target_host)
        job.refresh_from_db()

    return job
