import os
from pathlib import Path
from kubernetes import client, config
from kubernetes.client.rest import ApiException
from kubernetes.config.config_exception import ConfigException

from deployments.models import DeploymentRecord
from .models import KubernetesPodRecord


def get_kubeconfig_path() -> str:
    return os.environ.get('KUBECONFIG_PATH', '').strip()


def _load_k8s_clients():
    kubeconfig = get_kubeconfig_path()
    if not kubeconfig or not Path(kubeconfig).exists():
        raise ConfigException(
            'KUBECONFIG_PATH is not configured or file does not exist. '
            'Copy your K3s kubeconfig safely outside the repo and set KUBECONFIG_PATH in .env.'
        )
    config.load_kube_config(config_file=kubeconfig)
    return client.CoreV1Api(), client.AppsV1Api()


def get_cluster_overview() -> dict:
    try:
        core_v1, apps_v1 = _load_k8s_clients()
        nodes_resp = core_v1.list_node()
        ns_resp = core_v1.list_namespace()
        deps_resp = apps_v1.list_deployment_for_all_namespaces()
        svc_resp = core_v1.list_service_for_all_namespaces()
        pods_resp = core_v1.list_pod_for_all_namespaces()
    except (ConfigException, ApiException, Exception) as exc:
        return {
            'k8s_available': False,
            'error': str(exc),
            'nodes': [],
            'namespaces': [],
            'deployments': [],
            'services': [],
            'pods': [],
        }

    nodes = []
    for n in nodes_resp.items:
        conditions = {c.type: c.status for c in (n.status.conditions or [])}
        ready_status = 'Ready' if conditions.get('Ready') == 'True' else 'NotReady'
        labels = n.metadata.labels or {}
        roles = [k.split('/')[-1] for k in labels if k.startswith('node-role.kubernetes.io/')]
        nodes.append({
            'name': n.metadata.name,
            'status': ready_status,
            'roles': roles or ['worker'],
            'kubelet_version': n.status.node_info.kubelet_version if n.status.node_info else '',
        })

    namespaces = [
        {'name': ns.metadata.name, 'status': ns.status.phase if ns.status else 'Active'}
        for ns in ns_resp.items
    ]

    deployments = []
    for d in deps_resp.items:
        containers = d.spec.template.spec.containers if d.spec and d.spec.template and d.spec.template.spec else []
        image = containers[0].image if containers else ''
        deployments.append({
            'name': d.metadata.name,
            'namespace': d.metadata.namespace,
            'replicas': d.spec.replicas or 0,
            'ready_replicas': (d.status.ready_replicas or 0) if d.status else 0,
            'image': image,
        })

    services = []
    for s in svc_resp.items:
        ports = [f'{p.port}/{p.protocol}' for p in (s.spec.ports or [])]
        services.append({
            'name': s.metadata.name,
            'namespace': s.metadata.namespace,
            'type': s.spec.type if s.spec else 'ClusterIP',
            'cluster_ip': s.spec.cluster_ip if s.spec else '',
            'ports': ', '.join(ports),
        })

    pods = []
    for p in pods_resp.items:
        restarts = sum((cs.restart_count or 0) for cs in (p.status.container_statuses or [])) if p.status else 0
        phase = p.status.phase if p.status else 'Unknown'
        node_name = (p.spec.node_name or '') if p.spec else ''
        KubernetesPodRecord.objects.update_or_create(
            name=p.metadata.name,
            namespace=p.metadata.namespace,
            defaults={
                'node_name': node_name,
                'phase': phase,
                'restarts': restarts,
            },
        )
        pods.append({
            'name': p.metadata.name,
            'namespace': p.metadata.namespace,
            'node_name': node_name,
            'phase': phase,
            'restarts': restarts,
            'pod_ip': p.status.pod_ip if p.status else '',
        })

    return {
        'k8s_available': True,
        'nodes': nodes,
        'namespaces': namespaces,
        'deployments': deployments,
        'services': services,
        'pods': pods,
    }


def deploy_workload(*, user, app_name: str, image: str, namespace: str, replicas: int) -> dict:
    try:
        core_v1, apps_v1 = _load_k8s_clients()

        # Ensure namespace exists
        try:
            core_v1.read_namespace(name=namespace)
        except ApiException as exc:
            if exc.status == 404:
                core_v1.create_namespace(
                    body=client.V1Namespace(metadata=client.V1ObjectMeta(name=namespace))
                )
            else:
                raise

        deployment_body = client.V1Deployment(
            api_version='apps/v1',
            kind='Deployment',
            metadata=client.V1ObjectMeta(name=app_name, namespace=namespace, labels={'app': app_name, 'managed-by': 'kubeops'}),
            spec=client.V1DeploymentSpec(
                replicas=replicas,
                selector=client.V1LabelSelector(match_labels={'app': app_name}),
                template=client.V1PodTemplateSpec(
                    metadata=client.V1ObjectMeta(labels={'app': app_name}),
                    spec=client.V1PodSpec(
                        containers=[
                            client.V1Container(
                                name=app_name,
                                image=image,
                                image_pull_policy='IfNotPresent',
                                ports=[client.V1ContainerPort(container_port=8080)],
                                resources=client.V1ResourceRequirements(
                                    requests={'cpu': '50m', 'memory': '64Mi'},
                                    limits={'cpu': '200m', 'memory': '128Mi'},
                                ),
                                liveness_probe=client.V1Probe(
                                    http_get=client.V1HTTPGetAction(path='/healthz', port=8080),
                                    initial_delay_seconds=5,
                                    period_seconds=10,
                                ),
                                readiness_probe=client.V1Probe(
                                    http_get=client.V1HTTPGetAction(path='/healthz', port=8080),
                                    initial_delay_seconds=3,
                                    period_seconds=5,
                                ),
                            )
                        ]
                    ),
                ),
            ),
        )

        try:
            apps_v1.read_namespaced_deployment(name=app_name, namespace=namespace)
            apps_v1.patch_namespaced_deployment(name=app_name, namespace=namespace, body=deployment_body)
            action = 'updated'
        except ApiException as exc:
            if exc.status == 404:
                apps_v1.create_namespaced_deployment(namespace=namespace, body=deployment_body)
                action = 'created'
            else:
                raise

        DeploymentRecord.objects.create(
            app_name=app_name,
            image=image,
            namespace=namespace,
            replicas=replicas,
            status='ACTIVE',
            deployed_by=user,
        )

        return {'ok': True, 'action': action, 'app_name': app_name, 'namespace': namespace, 'replicas': replicas}
    except (ConfigException, ApiException, Exception) as exc:
        return {'ok': False, 'error': str(exc)}


def scale_deployment(*, namespace: str, name: str, replicas: int) -> dict:
    try:
        _, apps_v1 = _load_k8s_clients()
        apps_v1.patch_namespaced_deployment_scale(
            name=name,
            namespace=namespace,
            body={'spec': {'replicas': replicas}},
        )
        return {'ok': True, 'namespace': namespace, 'name': name, 'replicas': replicas}
    except (ConfigException, ApiException, Exception) as exc:
        return {'ok': False, 'error': str(exc)}


def delete_pod(*, namespace: str, name: str) -> dict:
    try:
        core_v1, _ = _load_k8s_clients()
        core_v1.delete_namespaced_pod(name=name, namespace=namespace)
        return {'ok': True, 'namespace': namespace, 'deleted_pod': name}
    except (ConfigException, ApiException, Exception) as exc:
        return {'ok': False, 'error': str(exc)}


def get_pod_logs(*, namespace: str, name: str, tail: int = 100) -> dict:
    try:
        core_v1, _ = _load_k8s_clients()
        logs = core_v1.read_namespaced_pod_log(name=name, namespace=namespace, tail_lines=min(max(tail, 10), 500))
        return {'ok': True, 'namespace': namespace, 'name': name, 'logs': logs}
    except (ConfigException, ApiException, Exception) as exc:
        return {'ok': False, 'error': str(exc)}
