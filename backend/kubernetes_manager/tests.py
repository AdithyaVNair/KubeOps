from unittest.mock import MagicMock, patch
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from deployments.models import DeploymentRecord
from kubernetes_manager.models import KubernetesPodRecord


class KubernetesManagerTests(APITestCase):
    def setUp(self):
        self.devops = User.objects.create_user(
            username='devops_k8s', password='StrongPassword123!', role=User.Role.DEVOPS
        )
        self.viewer = User.objects.create_user(
            username='viewer_k8s', password='StrongPassword123!', role=User.Role.VIEWER
        )

    def test_viewer_cannot_deploy_or_delete_pod(self):
        self.client.force_authenticate(user=self.viewer)
        resp = self.client.post(
            reverse('k8s-deploy'),
            {'app_name': 'sample-app', 'image': 'kubeops-sample-app:1.0.0', 'namespace': 'kubeops-apps', 'replicas': 2},
            format='json',
        )
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

        resp2 = self.client.post(
            reverse('k8s-pod-delete', kwargs={'namespace': 'kubeops-apps', 'name': 'sample-pod-1'})
        )
        self.assertEqual(resp2.status_code, status.HTTP_403_FORBIDDEN)

    @patch('kubernetes_manager.services._load_k8s_clients')
    def test_overview_syncs_pods_to_mysql(self, mock_load):
        core_v1 = MagicMock()
        apps_v1 = MagicMock()

        mock_node = MagicMock()
        mock_node.metadata.name = 'kubeops-k3s-node-01'
        mock_node.metadata.labels = {'node-role.kubernetes.io/control-plane': 'true'}
        cond = MagicMock()
        cond.type = 'Ready'
        cond.status = 'True'
        mock_node.status.conditions = [cond]
        mock_node.status.node_info.kubelet_version = 'v1.30.6+k3s1'
        core_v1.list_node.return_value.items = [mock_node]

        core_v1.list_namespace.return_value.items = []
        apps_v1.list_deployment_for_all_namespaces.return_value.items = []
        core_v1.list_service_for_all_namespaces.return_value.items = []

        mock_pod = MagicMock()
        mock_pod.metadata.name = 'kubeops-sample-app-7f9d-abc12'
        mock_pod.metadata.namespace = 'kubeops-apps'
        mock_pod.spec.node_name = 'kubeops-k3s-node-01'
        mock_pod.status.phase = 'Running'
        mock_pod.status.pod_ip = '10.42.0.15'
        mock_pod.status.container_statuses = []
        core_v1.list_pod_for_all_namespaces.return_value.items = [mock_pod]

        mock_load.return_value = (core_v1, apps_v1)

        self.client.force_authenticate(user=self.viewer)
        resp = self.client.get(reverse('k8s-overview'))
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertTrue(resp.data['k8s_available'])
        self.assertTrue(
            KubernetesPodRecord.objects.filter(name='kubeops-sample-app-7f9d-abc12', phase='Running').exists()
        )

    @patch('kubernetes_manager.services._load_k8s_clients')
    def test_devops_deploy_creates_deployment_record(self, mock_load):
        core_v1 = MagicMock()
        apps_v1 = MagicMock()
        from kubernetes.client.rest import ApiException
        apps_v1.read_namespaced_deployment.side_effect = ApiException(status=404)
        mock_load.return_value = (core_v1, apps_v1)

        self.client.force_authenticate(user=self.devops)
        resp = self.client.post(
            reverse('k8s-deploy'),
            {'app_name': 'sample-app', 'image': 'kubeops-sample-app:1.0.0', 'namespace': 'kubeops-apps', 'replicas': 2},
            format='json',
        )
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertTrue(DeploymentRecord.objects.filter(app_name='sample-app', namespace='kubeops-apps').exists())
