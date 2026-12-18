import json
import os
import re
import shutil
import subprocess
import threading
from pathlib import Path
from django.conf import settings
from django.utils import timezone

from infrastructure.services import is_aws_configured, sync_ec2_instances
from .models import TerraformJob

ALLOWED_INSTANCE_TYPES = ('t2.micro', 't3.micro', 't3.small')
COST_ESTIMATES = {
    't2.micro': {'hourly_usd': 0.0116, 'monthly_est_usd': 8.47, 'free_tier_note': '750 hrs/mo eligible only on legacy 12-month Free Tier accounts'},
    't3.micro': {'hourly_usd': 0.0104, 'monthly_est_usd': 7.59, 'free_tier_note': 'Check AWS Free Tier / Free Plan eligibility for your region'},
    't3.small': {'hourly_usd': 0.0208, 'monthly_est_usd': 15.18, 'free_tier_note': 'Paid instance (2 GB RAM); recommended for K3s. Stop when idle to save compute cost.'},
}
WORKSPACE_RE = re.compile(r'^[a-zA-Z0-9_-]{1,32}$')


def get_terraform_bin() -> str:
    return os.environ.get('TERRAFORM_BIN', 'terraform')


def is_terraform_installed() -> bool:
    return shutil.which(get_terraform_bin()) is not None


def get_source_tf_dir() -> Path:
    configured = os.environ.get('TERRAFORM_WORK_DIR', '../infrastructure/terraform')
    p = Path(configured)
    if not p.is_absolute():
        p = (Path(settings.BASE_DIR) / p).resolve()
    return p


def prepare_isolated_workspace(workspace: str, tfvars: dict | None = None) -> Path:
    if not WORKSPACE_RE.match(workspace):
        raise ValueError('Invalid workspace name. Use 1-32 alphanumeric, dash, or underscore characters.')

    src_dir = get_source_tf_dir()
    if not src_dir.exists():
        raise FileNotFoundError(f'Terraform source directory not found: {src_dir}')

    ws_root = Path(settings.BASE_DIR) / 'terraform_workspaces'
    ws_dir = ws_root / workspace
    ws_dir.mkdir(parents=True, exist_ok=True)

    for tf_file in src_dir.glob('*.tf'):
        shutil.copy2(tf_file, ws_dir / tf_file.name)

    if tfvars:
        (ws_dir / 'terraform.tfvars.json').write_text(json.dumps(tfvars, indent=2), encoding='utf-8')

    return ws_dir


def _run_terraform_subprocess(job_id: int, operation: str, ws_dir: Path, region: str) -> None:
    job = TerraformJob.objects.get(id=job_id)
    job.status = TerraformJob.Status.RUNNING
    job.save(update_fields=['status'])

    tf_bin = get_terraform_bin()
    cmd = [tf_bin, operation, '-no-color', '-input=false']
    if operation in ('apply', 'destroy'):
        cmd.append('-auto-approve')

    try:
        proc = subprocess.run(
            cmd,
            cwd=str(ws_dir),
            capture_output=True,
            text=True,
            timeout=600,
        )
        job.output_logs = proc.stdout or ''
        job.error_details = proc.stderr or ''
        job.completed_at = timezone.now()
        job.status = TerraformJob.Status.SUCCESS if proc.returncode == 0 else TerraformJob.Status.FAILED
        job.save(update_fields=['output_logs', 'error_details', 'completed_at', 'status'])

        if proc.returncode == 0 and operation in ('apply', 'destroy') and is_aws_configured():
            sync_ec2_instances(region=region)
    except FileNotFoundError:
        job.status = TerraformJob.Status.FAILED
        job.error_details = f'Terraform binary "{tf_bin}" not found on PATH.'
        job.completed_at = timezone.now()
        job.save(update_fields=['status', 'error_details', 'completed_at'])
    except subprocess.TimeoutExpired:
        job.status = TerraformJob.Status.FAILED
        job.error_details = 'Terraform operation timed out after 600 seconds.'
        job.completed_at = timezone.now()
        job.save(update_fields=['status', 'error_details', 'completed_at'])
    except Exception as exc:
        job.status = TerraformJob.Status.FAILED
        job.error_details = str(exc)
        job.completed_at = timezone.now()
        job.save(update_fields=['status', 'error_details', 'completed_at'])


def launch_terraform_job(
    *,
    user,
    operation: str,
    workspace: str,
    tfvars: dict | None = None,
    run_async: bool = True,
) -> TerraformJob:
    ws_dir = prepare_isolated_workspace(workspace, tfvars=tfvars)
    region = (tfvars or {}).get('aws_region') or os.environ.get('AWS_REGION', 'us-east-1')

    job = TerraformJob.objects.create(
        operation=operation,
        workspace=workspace,
        status=TerraformJob.Status.PENDING,
        started_by=user,
    )

    if run_async:
        t = threading.Thread(
            target=_run_terraform_subprocess,
            args=(job.id, operation, ws_dir, region),
            daemon=True,
        )
        t.start()
    else:
        _run_terraform_subprocess(job.id, operation, ws_dir, region)
        job.refresh_from_db()

    return job
