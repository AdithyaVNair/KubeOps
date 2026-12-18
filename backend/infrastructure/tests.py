from unittest.mock import MagicMock, patch
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from infrastructure.models import CloudInstance


class InfrastructureSyncTests(APITestCase):
    def setUp(self):
        self.devops = User.objects.create_user(
            username='devops', password='StrongPassword123!', role=User.Role.DEVOPS
        )
        self.viewer = User.objects.create_user(
            username='viewer', password='StrongPassword123!', role=User.Role.VIEWER
        )

    def test_viewer_cannot_trigger_ec2_sync(self):
        self.client.force_authenticate(user=self.viewer)
        response = self.client.post(reverse('infrastructure-sync'))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    @patch('infrastructure.services.boto3.client')
    def test_devops_syncs_ec2_instances_from_aws_api(self, mock_boto_client):
        mock_ec2 = MagicMock()
        mock_ec2.describe_instances.return_value = {
            'Reservations': [
                {
                    'Instances': [
                        {
                            'InstanceId': 'i-0abc123456789def0',
                            'InstanceType': 't3.small',
                            'Placement': {'AvailabilityZone': 'us-east-1a'},
                            'State': {'Name': 'running'},
                            'PublicIpAddress': '54.10.20.30',
                            'PrivateIpAddress': '172.31.10.5',
                            'Tags': [{'Key': 'Name', 'Value': 'kubeops-k3s-node-01'}],
                        }
                    ]
                }
            ]
        }
        mock_boto_client.return_value = mock_ec2

        self.client.force_authenticate(user=self.devops)
        response = self.client.post(reverse('infrastructure-sync'), {'region': 'us-east-1'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['synced_count'], 1)
        self.assertTrue(
            CloudInstance.objects.filter(instance_id='i-0abc123456789def0', state='running').exists()
        )
