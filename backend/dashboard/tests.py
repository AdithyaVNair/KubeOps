from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User


class DashboardOverviewTests(APITestCase):
    def setUp(self):
        self.viewer = User.objects.create_user(
            username='viewer', password='StrongPassword123!', role=User.Role.VIEWER
        )

    def test_overview_requires_authentication(self):
        response = self.client.get(reverse('dashboard-overview'))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_overview_returns_real_counts_and_unavailable_integrations(self):
        self.client.force_authenticate(user=self.viewer)
        response = self.client.get(reverse('dashboard-overview'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['overview_cards']['total_ec2_instances'], 0)
        self.assertEqual(response.data['infrastructure_telemetry']['status'], 'unavailable')
        self.assertIsNone(response.data['infrastructure_telemetry']['cpu_utilization_percent'])
