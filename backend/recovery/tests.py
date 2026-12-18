from unittest.mock import MagicMock, patch
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from audit_logs.models import AuditLog
from recovery.models import Incident, RecoveryAction


class RecoveryEngineTests(APITestCase):
    def setUp(self):
        self.devops = User.objects.create_user(
            username='devops_rec', password='StrongPassword123!', role=User.Role.DEVOPS
        )
        self.viewer = User.objects.create_user(
            username='viewer_rec', password='StrongPassword123!', role=User.Role.VIEWER
        )
        self.incident = Incident.objects.create(
            title='K8s Deployment Degraded: kubeops-apps/kubeops-sample-app',
            source='kubernetes',
            target_resource='kubeops-apps/kubeops-sample-app',
            severity=Incident.Severity.CRITICAL,
            status=Incident.Status.OPEN,
        )

    def test_viewer_cannot_execute_recovery(self):
        self.client.force_authenticate(user=self.viewer)
        resp = self.client.post(
            reverse('recovery-execute'),
            {'incident_id': self.incident.id, 'policy_name': 'restart_k8s_deployment'},
            format='json',
        )
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    def test_rejects_unapproved_recovery_policy(self):
        self.client.force_authenticate(user=self.devops)
        resp = self.client.post(
            reverse('recovery-execute'),
            {'incident_id': self.incident.id, 'policy_name': 'reboot_entire_ec2'},
            format='json',
        )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

    @patch('recovery.services._load_k8s_clients')
    def test_devops_executes_rolling_restart_and_resolves_incident(self, mock_load):
        core_v1 = MagicMock()
        apps_v1 = MagicMock()
        mock_load.return_value = (core_v1, apps_v1)

        self.client.force_authenticate(user=self.devops)
        resp = self.client.post(
            reverse('recovery-execute'),
            {'incident_id': self.incident.id, 'policy_name': 'restart_k8s_deployment'},
            format='json',
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data['status'], 'SUCCESS')

        self.incident.refresh_from_db()
        self.assertEqual(self.incident.status, Incident.Status.RESOLVED)
        self.assertTrue(RecoveryAction.objects.filter(incident=self.incident, status='SUCCESS').exists())
        self.assertTrue(AuditLog.objects.filter(action='RECOVERY_EXECUTE').exists())
