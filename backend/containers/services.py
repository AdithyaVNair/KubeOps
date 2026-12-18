from pathlib import Path
import re
import docker
from docker.errors import DockerException, NotFound
from django.conf import settings

from .models import DockerContainer

ALLOWED_ACTIONS = ('start', 'stop', 'restart')
TAG_RE = re.compile(r'^[a-zA-Z0-9._-]{1,32}$')


def _get_client():
    return docker.from_env(timeout=5)


def list_containers_and_images() -> dict:
    try:
        client = _get_client()
        client.ping()
        raw_containers = client.containers.list(all=True)
        raw_images = client.images.list()
    except DockerException as exc:
        return {
            'docker_available': False,
            'error': f'Docker daemon unreachable: {exc}',
            'containers': [],
            'images': [],
        }

    containers_data = []
    seen_ids: set[str] = set()
    for c in raw_containers:
        short_id = c.short_id
        seen_ids.add(short_id)
        image_tags = c.image.tags if c.image and c.image.tags else [str(c.attrs.get('Config', {}).get('Image', 'unknown'))]
        image_name = image_tags[0]

        DockerContainer.objects.update_or_create(
            container_id=short_id,
            defaults={
                'name': c.name,
                'image': image_name,
                'status': c.status,
                'host_name': 'local-docker',
            },
        )
        containers_data.append({
            'id': short_id,
            'name': c.name,
            'image': image_name,
            'status': c.status,
            'ports': c.ports or {},
            'created': c.attrs.get('Created', ''),
        })

    if seen_ids:
        DockerContainer.objects.filter(host_name='local-docker').exclude(container_id__in=seen_ids).delete()

    images_data = []
    for img in raw_images:
        size_mb = round((img.attrs.get('Size', 0) or 0) / (1024 * 1024), 2)
        images_data.append({
            'id': img.short_id,
            'tags': img.tags or ['<none>:<none>'],
            'size_mb': size_mb,
        })

    return {
        'docker_available': True,
        'containers': containers_data,
        'images': images_data,
    }


def get_container_logs(container_id: str, tail: int = 100) -> dict:
    try:
        client = _get_client()
        container = client.containers.get(container_id)
        logs = container.logs(tail=min(max(tail, 10), 500)).decode('utf-8', errors='replace')
        return {'ok': True, 'container_id': container.short_id, 'name': container.name, 'logs': logs}
    except NotFound:
        return {'ok': False, 'error': f'Container "{container_id}" not found.'}
    except DockerException as exc:
        return {'ok': False, 'error': f'Docker error: {exc}'}


def perform_container_action(container_id: str, action: str) -> dict:
    if action not in ALLOWED_ACTIONS:
        return {'ok': False, 'error': f'Unsupported action "{action}". Allowed: {ALLOWED_ACTIONS}'}

    try:
        client = _get_client()
        container = client.containers.get(container_id)
        getattr(container, action)()
        container.reload()
        DockerContainer.objects.filter(container_id=container.short_id).update(status=container.status)
        return {'ok': True, 'container_id': container.short_id, 'name': container.name, 'status': container.status}
    except NotFound:
        return {'ok': False, 'error': f'Container "{container_id}" not found.'}
    except DockerException as exc:
        return {'ok': False, 'error': f'Docker error: {exc}'}


def build_sample_image(tag: str = '1.0.0') -> dict:
    if not TAG_RE.match(tag):
        return {'ok': False, 'error': 'Invalid image tag. Use 1-32 alphanumeric, dot, dash, or underscore chars.'}

    sample_dir = (Path(settings.BASE_DIR).parent / 'docker' / 'sample-app').resolve()
    if not sample_dir.exists():
        return {'ok': False, 'error': f'Sample app directory not found: {sample_dir}'}

    image_tag = f'kubeops-sample-app:{tag}'
    try:
        client = _get_client()
        image, build_logs = client.images.build(path=str(sample_dir), tag=image_tag, rm=True)
        log_lines = [entry.get('stream', '').strip() for entry in build_logs if entry.get('stream')]
        return {
            'ok': True,
            'image_id': image.short_id,
            'tag': image_tag,
            'logs': '\n'.join(log_lines[-30:]),
        }
    except DockerException as exc:
        return {'ok': False, 'error': f'Docker build failed: {exc}'}
