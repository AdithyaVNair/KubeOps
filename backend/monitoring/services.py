from datetime import datetime, timezone as dt_timezone
import os
from pathlib import Path

from recovery.models import Incident
from .models import MonitoredHost, MonitoredService

HOST_STATE_MAP = {'0': 'UP', '1': 'DOWN', '2': 'UNREACHABLE'}
SERVICE_STATE_MAP = {'0': 'OK', '1': 'WARNING', '2': 'CRITICAL', '3': 'UNKNOWN'}


def get_status_dat_path() -> str:
    return os.environ.get('NAGIOS_STATUS_DAT_PATH', '').strip()


def is_nagios_configured() -> bool:
    p = get_status_dat_path()
    return bool(p and Path(p).exists())


def parse_nagios_status_dat(content: str) -> tuple[list[dict], list[dict]]:
    """
    Parses Nagios Core status.dat format into hoststatus and servicestatus dicts.
    """
    hosts: list[dict] = []
    services: list[dict] = []

    current_type: str | None = None
    current_block: dict[str, str] = {}

    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line or line.startswith('#'):
            continue
        if line == 'hoststatus {':
            current_type = 'host'
            current_block = {}
            continue
        if line == 'servicestatus {':
            current_type = 'service'
            current_block = {}
            continue
        if line == '}' and current_type:
            if current_type == 'host':
                hosts.append(current_block)
            elif current_type == 'service':
                services.append(current_block)
            current_type = None
            current_block = {}
            continue
        if current_type and '=' in line:
            key, val = line.split('=', 1)
            current_block[key.strip()] = val.strip()

    return hosts, services


def _parse_unix_ts(raw_ts: str | None):
    if not raw_ts:
        return None
    try:
        ts_int = int(raw_ts)
        if ts_int <= 0:
            return None
        return datetime.fromtimestamp(ts_int, tz=dt_timezone.utc)
    except ValueError:
        return None


def sync_nagios_status() -> dict:
    """
    Reads NAGIOS_STATUS_DAT_PATH, updates MonitoredHost/MonitoredService in MySQL,
    and records Incident entries for CRITICAL service failures.
    """
    path_str = get_status_dat_path()
    if not path_str or not Path(path_str).exists():
        return {
            'ok': False,
            'error': 'NAGIOS_STATUS_DAT_PATH is not configured or status.dat file does not exist.',
            'hosts_synced': 0,
            'services_synced': 0,
            'incidents_created': 0,
        }

    content = Path(path_str).read_text(encoding='utf-8', errors='replace')
    raw_hosts, raw_services = parse_nagios_status_dat(content)

    hosts_synced = 0
    services_synced = 0
    incidents_created = 0

    for h in raw_hosts:
        hostname = h.get('host_name')
        if not hostname:
            continue
        status_str = HOST_STATE_MAP.get(h.get('current_state', ''), 'UNKNOWN')
        MonitoredHost.objects.update_or_create(
            hostname=hostname,
            defaults={
                'address': h.get('address', '0.0.0.0'),
                'status': status_str,
                'last_check': _parse_unix_ts(h.get('last_check')),
                'plugin_output': h.get('plugin_output', ''),
            },
        )
        hosts_synced += 1

    for s in raw_services:
        hostname = s.get('host_name')
        service_desc = s.get('service_description')
        if not hostname or not service_desc:
            continue

        host_obj, _ = MonitoredHost.objects.get_or_create(
            hostname=hostname,
            defaults={'address': '0.0.0.0', 'status': 'UNKNOWN'},
        )
        svc_status = SERVICE_STATE_MAP.get(s.get('current_state', ''), 'UNKNOWN')
        plugin_out = s.get('plugin_output', '')

        MonitoredService.objects.update_or_create(
            host=host_obj,
            service_name=service_desc,
            defaults={
                'status': svc_status,
                'last_check': _parse_unix_ts(s.get('last_check')),
                'plugin_output': plugin_out,
            },
        )
        services_synced += 1

        target = f'{hostname}:{service_desc}'
        if svc_status == 'CRITICAL':
            exists = Incident.objects.filter(
                target_resource=target,
                status__in=[Incident.Status.OPEN, Incident.Status.RECOVERING],
            ).exists()
            if not exists:
                Incident.objects.create(
                    title=f'Nagios CRITICAL: {service_desc} on {hostname}',
                    source='nagios',
                    target_resource=target,
                    severity=Incident.Severity.CRITICAL,
                    status=Incident.Status.OPEN,
                )
                incidents_created += 1

    return {
        'ok': True,
        'hosts_synced': hosts_synced,
        'services_synced': services_synced,
        'incidents_created': incidents_created,
    }
