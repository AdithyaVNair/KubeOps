from unittest.mock import patch
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from terraform_manager.models import TerraformJob


class TerraformManagerTests(APITestCase):
    def setUp(self):
        self.devops = User.objects.create_user(
            username='devops_tf', password='StrongPassword123!', role=User.Role.DEVOPS
        )
        self.viewer = User.objects.create_user(
            username='viewer_tf', password='StrongPassword123!', role=User.Role.VIEWER
        )

    def test_apply_blocks_open_ssh_cidr_and_unconfirmed_billable(self):
        self.client.force_authenticate(user=self.devops)
        # 0.0.0.0/0 must be rejected
        resp = self.client.post(
            reverse('terraform-apply'),
            {
                'workspace': 'dev',
                'instance_type': 't3.small',
                'allowed_ssh_cidr': '0.0.0.0/0',
                'allowed_control_plane_cidr': '203.0.113.10/32',
                'confirm_billable': True,
            },
            format='json',
        )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

        # Missing confirm_billable=True must be rejected
        resp2 = self.client.post(
            reverse('terraform-apply'),
            {
                'workspace': 'dev',
                'instance_type': 't3.small',
                'allowed_ssh_cidr': '203.0.113.10/32',
                'allowed_control_plane_cidr': '203.0.113.10/32',
                'confirm_billable': False,
            },
            format='json',
        )
        self.assertEqual(resp2.status_code, status.HTTP_400_BAD_REQUEST)

    def test_destroy_requires_explicit_confirmation(self):
        self.client.force_authenticate(user=self.devops)
        resp = self.client.post(
            reverse('terraform-destroy'),
            {'workspace': 'dev', 'confirm_destroy': False},
            format='json',
        )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

    @patch('terraform_manager.views.launch_terraform_job')
    def test_plan_creates_job_for_devops(self, mock_launch):
        mock_job = TerraformJob.objects.create(
            operation=TerraformJob.Operation.PLAN,
            workspace='dev',
            status=TerraformJob.Status.PENDING,
            started_by=self.devops,
        )
        mock_launch.return_value = mock_job

        self.client.force_authenticate(user=self.devops)
        resp = self.client.post(
            reverse('terraform-plan'),
            {
                'workspace': 'dev',
                'instance_type': 't3.small',
                'allowed_ssh_cidr': '203.0.113.10/32',
                'allowed_control_plane_cidr': '203.0.113.10/32',
            },
            format='json',
        )
        self.assertEqual(resp.status_code, status.HTTP_202_ACCEPTED)
        mock_launch.assert_called_once()
