from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from audit_logs.models import AuditLog


class AccountsRBACTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username='admin_user', password='StrongPassword123!', role=User.Role.ADMIN
        )
        self.devops = User.objects.create_user(
            username='devops_user', password='StrongPassword123!', role=User.Role.DEVOPS
        )
        self.viewer = User.objects.create_user(
            username='viewer_user', password='StrongPassword123!', role=User.Role.VIEWER
        )

    def test_login_returns_jwt_and_logs_audit_event(self):
        response = self.client.post(
            reverse('accounts-login'),
            {'username': 'admin_user', 'password': 'StrongPassword123!'},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertEqual(response.data['user']['role'], User.Role.ADMIN)
        self.assertTrue(AuditLog.objects.filter(action='AUTH_LOGIN', user=self.admin).exists())

    def test_viewer_cannot_list_or_create_users(self):
        self.client.force_authenticate(user=self.viewer)
        response = self.client.get(reverse('accounts-users'))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_create_devops_user(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.post(
            reverse('accounts-users'),
            {
                'username': 'new_devops',
                'email': 'devops@kubeops.local',
                'password': 'StrongPassword123!',
                'role': User.Role.DEVOPS,
            },
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username='new_devops', role=User.Role.DEVOPS).exists())
        self.assertTrue(AuditLog.objects.filter(action='USER_CREATED').exists())
