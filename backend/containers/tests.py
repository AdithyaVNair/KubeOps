from unittest.mock import MagicMock, patch
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from containers.models import DockerContainer


class ContainersAPITests(APITestCase):
    def setUp(self):
        self.devops = User.objects.create_user(
            username='devops_doc', password='StrongPassword123!', role=User.Role.DEVOPS
        )
        self.viewer = User.objects.create_user(
            username='viewer_doc', password='StrongPassword123!', role=User.Role.VIEWER
        )

    def test_viewer_cannot_trigger_container_action(self):
        self.client.force_authenticate(user=self.viewer)
        resp = self.client.post(
            reverse('containers-action', kwargs={'container_id': 'abc123'}),
            {'action': 'restart'},
            format='json',
        )
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    @patch('containers.services.docker.from_env')
    def test_list_containers_syncs_with_mysql(self, mock_from_env):
        mock_client = MagicMock()
        mock_c = MagicMock()
        mock_c.short_id = 'abc123def456'
        mock_c.name = 'kubeops-sample-app'
        mock_c.status = 'running'
        mock_c.ports = {'8080/tcp': [{'HostPort': '8080'}]}
        mock_c.attrs = {'Created': '2026-12-17T04:00:00Z'}
        mock_c.image.tags = ['kubeops-sample-app:1.0.0']

        mock_client.containers.list.return_value = [mock_c]
        mock_client.images.list.return_value = []
        mock_from_env.return_value = mock_client

        self.client.force_authenticate(user=self.viewer)
        resp = self.client.get(reverse('containers-list'))
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertTrue(resp.data['docker_available'])
        self.assertEqual(len(resp.data['containers']), 1)
        self.assertTrue(DockerContainer.objects.filter(container_id='abc123def456', status='running').exists())

    @patch('containers.services.docker.from_env')
    def test_devops_can_restart_container(self, mock_from_env):
        mock_client = MagicMock()
        mock_c = MagicMock()
        mock_c.short_id = 'abc123def456'
        mock_c.name = 'kubeops-sample-app'
        mock_c.status = 'running'
        mock_client.containers.get.return_value = mock_c
        mock_from_env.return_value = mock_client

        self.client.force_authenticate(user=self.devops)
        resp = self.client.post(
            reverse('containers-action', kwargs={'container_id': 'abc123def456'}),
            {'action': 'restart'},
            format='json',
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        mock_c.restart.assert_called_once()
