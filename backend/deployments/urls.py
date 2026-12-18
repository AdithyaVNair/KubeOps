from django.urls import path
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.permissions import IsViewerOrAbove
from .models import DeploymentRecord


class DeploymentListView(APIView):
    permission_classes = (IsViewerOrAbove,)

    def get(self, request):
        records = list(
            DeploymentRecord.objects.values(
                'id', 'app_name', 'image', 'namespace', 'replicas', 'status', 'deployed_at'
            )[:25]
        )
        return Response({
            'integration_status': 'not_configured',
            'message': 'Kubernetes deployment orchestration will be enabled in Phase 5.',
            'results': records,
        })


urlpatterns = [
    path('', DeploymentListView.as_view(), name='deployments-list'),
]
