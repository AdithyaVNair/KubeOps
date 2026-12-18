from unittest.mock import patch
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from ansible_manager.models import AnsibleJob


class AnsibleManagerTests(APITestCase):
    def setUp(self):
        self.devops = User.objects.create_user(
            username='devops_ans', password='StrongPassword123!', role=User.Role.DEVOPS
        )
        self.viewer = User.objects.create_user(
            username='viewer_ans', password='StrongPassword123!', role=User.Role.VIEWER
        )

    def test_viewer_cannot_execute_playbook(self):
        self.client.force_authenticate(user=self.viewer)
        resp = self.client.post(
            reverse('ansible-execute'),
            {'playbook': 'ubuntu_init', 'target_host': '203.0.113.10'},
            format='json',
        )
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    def test_rejects_non_allowlisted_playbook_or_bad_ip(self):
        self.client.force_authenticate(user=self.devops)
        resp = self.client.post(
            reverse('ansible-execute'),
            {'playbook': 'arbitrary_rm_rf', 'target_host': '203.0.113.10'},
            format='json',
        )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

        resp2 = self.client.post(
            reverse('ansible-execute'),
            {'playbook': 'ubuntu_init', 'target_host': '1.2.3.4; rm -rf /'},
            format='json',
        )
        self.assertEqual(resp2.status_code, status.HTTP_400_BAD_REQUEST)

    @patch('ansible_manager.views.launch_ansible_job')
    def test_devops_launches_predefined_playbook(self, mock_launch):
        mock_job = AnsibleJob.objects.create(
            playbook_name='01_ubuntu_init.yml',
            target_server='203.0.113.10',
            status=AnsibleJob.Status.PENDING,
            started_by=self.devops,
        )
        mock_launch.return_value = mock_job
        self.client.force_authenticate(user=self.devops)
        resp = self.client.post(
            reverse('ansible-execute'),
            {'playbook': 'ubuntu_init', 'target_host': '203.0.113.10'},
            format='json',
        )
        self.assertEqual(resp.status_code, status.HTTP_202_ACCEPTED)
        mock_launch.assert_called_once()
