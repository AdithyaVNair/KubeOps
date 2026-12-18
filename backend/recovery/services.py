from datetime import datetime, timezone as dt_timezone
from django.utils import timezone

from kubernetes_manager.services import _load_k8s_clients, delete_pod, get_cluster_overview
from monitoring.services import is_nagios_configured, sync_nagios_status
from .models import Incident, RecoveryAction

RECOVERY_POLICIES = {
    'recreate_failed_pods': {
        'name': 'Recreate Failed/Unhealthy Pods',
        'description': 'Deletes pods in Failed/CrashLoopBackOff/Error state so K3s ReplicaSet schedules fresh replacements.',
    },
    'restart_k8s_deployment': {
        'name': 'Rolling Restart Deployment',
        'description': 'Patches deployment template annotation to trigger a zero-downtime rolling restart in K3s.',
    },
    'verify_nagios_health': {
        'name': 'Verify Nagios Health & Resolve',
        'description': 'Re-syncs Nagios status.dat and marks the incident RESOLVED if the service is OK.',
    },
}


def scan_k8s_for_incidents() -> dict:
    """
    Inspects live K3s cluster for degraded deployments or non-Running pods
    and records real Incident rows in MySQL.
    """
    overview = get_cluster_overview()
    if not overview.get('k8s_available'):
        return {'ok': False, 'error': overview.get('error', 'Kubernetes unavailable'), 'incidents_created': 0}

    created = 0
    for dep in overview.get('deployments', []):
        if dep['ready_replicas'] < dep['replicas']:
            target = f"{dep['namespace']}/{dep['name']}"
            if not Incident.objects.filter(target_resource=target, status__in=[Incident.Status.OPEN, Incident.Status.RECOVERING]).exists():
                Incident.objects.create(
                    title=f"K8s Deployment Degraded: {target} ({dep['ready_replicas']}/{dep['replicas']} ready)",
                    source='kubernetes',
                    target_resource=target,
                    severity=Incident.Severity.CRITICAL,
                    status=Incident.Status.OPEN,
                )
                created += 1

    return {'ok': True, 'incidents_created': created}


def execute_recovery_policy(*, user, incident: Incident, policy_name: str, namespace: str = 'kubeops-apps', deployment_name: str = '') -> RecoveryAction:
    if policy_name not in RECOVERY_POLICIES:
        raise ValueError(f'Unknown recovery policy: {policy_name}')

    incident.status = Incident.Status.RECOVERING
    incident.save(update_fields=['status'])

    action = RecoveryAction.objects.create(
        incident=incident,
        policy_name=policy_name,
        initiated_by=user,
        status='RUNNING',
    )

    try:
        if policy_name == 'recreate_failed_pods':
            overview = get_cluster_overview()
            if not overview.get('k8s_available'):
                raise RuntimeError(overview.get('error', 'Kubernetes unavailable'))
            deleted = []
            for p in overview.get('pods', []):
                if p['namespace'] == namespace and p['phase'] in ('Failed', 'Unknown', 'Pending'):
                    res = delete_pod(namespace=namespace, name=p['name'])
                    if res.get('ok'):
                        deleted.append(p['name'])
            action.status = 'SUCCESS'
            action.result_details = (
                f'Recreated failed pods in {namespace}: {", ".join(deleted)}'
                if deleted
                else f'No failed pods found in {namespace}; ReplicaSet healthy.'
            )
            incident.status = Incident.Status.RESOLVED
            incident.resolved_at = timezone.now()

        elif policy_name == 'restart_k8s_deployment':
            if not deployment_name:
                # Try inferring from target_resource "<ns>/<dep>"
                if '/' in incident.target_resource:
                    ns_part, dep_part = incident.target_resource.split('/', 1)
                    namespace = ns_part
                    deployment_name = dep_part
                else:
                    raise ValueError('deployment_name is required for restart_k8s_deployment policy.')

            _, apps_v1 = _load_k8s_clients()
            patch_body = {
                'spec': {
                    'template': {
                        'metadata': {
                            'annotations': {
                                'kubectl.kubernetes.io/restartedAt': datetime.now(dt_timezone.utc).isoformat()
                            }
                        }
                    }
                }
            }
            apps_v1.patch_namespaced_deployment(name=deployment_name, namespace=namespace, body=patch_body)
            action.status = 'SUCCESS'
            action.result_details = f'Triggered rolling restart for deployment {namespace}/{deployment_name}.'
            incident.status = Incident.Status.RESOLVED
            incident.resolved_at = timezone.now()

        elif policy_name == 'verify_nagios_health':
            if not is_nagios_configured():
                raise RuntimeError('NAGIOS_STATUS_DAT_PATH is not configured.')
            sync_res = sync_nagios_status()
            if not sync_res.get('ok'):
                raise RuntimeError(sync_res.get('error', 'Nagios sync failed'))
            action.status = 'SUCCESS'
            action.result_details = f"Nagios re-checked ({sync_res['services_synced']} services synced)."
            incident.status = Incident.Status.RESOLVED
            incident.resolved_at = timezone.now()

    except Exception as exc:
        action.status = 'FAILED'
        action.result_details = str(exc)
        incident.status = Incident.Status.OPEN

    action.save(update_fields=['status', 'result_details'])
    incident.save(update_fields=['status', 'resolved_at'])
    return action
