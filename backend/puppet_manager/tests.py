import io
import json
from unittest.mock import patch
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from puppet_manager.models import PuppetNode


class PuppetManagerTests(APITestCase):
    def setUp(self):
        self.devops = User.objects.create_user(
            username='devops_pup', password='StrongPassword123!', role=User.Role.DEVOPS
        )

    def test_sync_fails_gracefully_when_puppetdb_unconfigured(self):
        self.client.force_authenticate(user=self.devops)
        resp = self.client.post(reverse('puppet-sync'))
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

    @patch.dict('os.environ', {'PUPPETDB_URL': 'http://localhost:8080'})
    @patch('puppet_manager.services.urllib.request.urlopen')
    def test_sync_updates_nodes_from_puppetdb(self, mock_urlopen):
        payload = json.dumps([
            {
                'certname': 'kubeops-k3s-node-01.internal',
                'report_environment': 'production',
                'latest_report_status': 'unchanged',
                'expired': False,
                'report_timestamp': '2026-12-17T04:00:00Z',
            }
        ]).encode('utf-8')
        mock_resp = io.BytesIO(payload)
        mock_resp.__enter__ = lambda s: s
        mock_resp.__exit__ = lambda s, *args: None
        mock_urlopen.return_value = mock_resp

        self.client.force_authenticate(user=self.devops)
        resp = self.client.post(reverse('puppet-sync'))
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data['synced_count'], 1)
        self.assertTrue(
            PuppetNode.objects.filter(
                certname='kubeops-k3s-node-01.internal',
                status=PuppetNode.Status.COMPLIANT,
            ).exists()
        )
