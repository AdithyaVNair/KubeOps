import tempfile
from pathlib import Path
from unittest.mock import patch
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from monitoring.models import MonitoredHost, MonitoredService
from recovery.models import Incident

SAMPLE_STATUS_DAT = """
hoststatus {
    host_name=kubeops-k3s-node-01
    address=203.0.113.10
    current_state=0
    last_check=1765940000
    plugin_output=PING OK - Packet loss = 0%, RTA = 1.20 ms
}

servicestatus {
    host_name=kubeops-k3s-node-01
    service_description=CPU Load (NRPE)
    current_state=0
    last_check=1765940005
    plugin_output=OK - load average: 0.25, 0.30, 0.28
}

servicestatus {
    host_name=kubeops-k3s-node-01
    service_description=K3s Sample App HTTP /healthz
    current_state=2
    last_check=1765940010
    plugin_output=CRITICAL - Connection refused on port 30080
}
"""


class NagiosMonitoringTests(APITestCase):
    def setUp(self):
        self.devops = User.objects.create_user(
            username='devops_mon', password='StrongPassword123!', role=User.Role.DEVOPS
        )

    def test_sync_parses_status_dat_and_creates_critical_incident(self):
        with tempfile.NamedTemporaryFile('w', delete=False, suffix='.dat') as tmp:
            tmp.write(SAMPLE_STATUS_DAT)
            tmp_path = tmp.name

        try:
            with patch.dict('os.environ', {'NAGIOS_STATUS_DAT_PATH': tmp_path}):
                self.client.force_authenticate(user=self.devops)
                resp = self.client.post(reverse('monitoring-sync'))
                self.assertEqual(resp.status_code, status.HTTP_200_OK)
                self.assertEqual(resp.data['hosts_synced'], 1)
                self.assertEqual(resp.data['services_synced'], 2)
                self.assertEqual(resp.data['incidents_created'], 1)

                self.assertTrue(MonitoredHost.objects.filter(hostname='kubeops-k3s-node-01', status='UP').exists())
                self.assertTrue(
                    MonitoredService.objects.filter(
                        service_name='K3s Sample App HTTP /healthz',
                        status='CRITICAL',
                    ).exists()
                )
                self.assertTrue(
                    Incident.objects.filter(
                        target_resource='kubeops-k3s-node-01:K3s Sample App HTTP /healthz',
                        severity=Incident.Severity.CRITICAL,
                        status=Incident.Status.OPEN,
                    ).exists()
                )
        finally:
            Path(tmp_path).unlink(missing_ok=True)
