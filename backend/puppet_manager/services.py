import json
import os
import urllib.error
import urllib.request
from django.utils.dateparse import parse_datetime

from .models import PuppetNode


def get_puppetdb_url() -> str:
    return os.environ.get('PUPPETDB_URL', '').strip().rstrip('/')


def is_puppet_configured() -> bool:
    return bool(get_puppetdb_url())


def sync_puppet_nodes() -> dict:
    """
    Queries PuppetDB /pdb/query/v4/nodes and reconciles PuppetNode records in MySQL.
    Never fabricates node compliance when PUPPETDB_URL is not configured.
    """
    base_url = get_puppetdb_url()
    if not base_url:
        return {
            'ok': False,
            'error': 'PUPPETDB_URL is not configured. Start local Puppet Server/PuppetDB and set PUPPETDB_URL in .env.',
            'synced_count': 0,
        }

    url = f'{base_url}/pdb/query/v4/nodes'
    try:
        req = urllib.request.Request(url, headers={'Accept': 'application/json'})
        with urllib.request.urlopen(req, timeout=10) as resp:
            nodes_data = json.loads(resp.read().decode('utf-8'))
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        return {
            'ok': False,
            'error': f'Failed to query PuppetDB at {url}: {exc}',
            'synced_count': 0,
        }

    synced_count = 0
    for node in nodes_data:
        certname = node.get('certname')
        if not certname:
            continue
        latest_status = (node.get('latest_report_status') or 'unknown').lower()
        if latest_status == 'unchanged':
            mapped_status = PuppetNode.Status.COMPLIANT
        elif latest_status == 'changed':
            mapped_status = PuppetNode.Status.CHANGED
        elif latest_status == 'failed':
            mapped_status = PuppetNode.Status.FAILED
        else:
            mapped_status = PuppetNode.Status.UNKNOWN

        report_ts = node.get('report_timestamp')
        parsed_ts = parse_datetime(report_ts) if report_ts else None

        PuppetNode.objects.update_or_create(
            certname=certname,
            defaults={
                'environment': node.get('report_environment') or 'production',
                'status': mapped_status,
                'is_connected': not bool(node.get('expired')),
                'last_run_at': parsed_ts,
            },
        )
        synced_count += 1

    return {'ok': True, 'synced_count': synced_count}
