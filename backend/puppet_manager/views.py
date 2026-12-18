from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsDevOpsOrAdmin, IsViewerOrAbove
from audit_logs.models import AuditLog
from audit_logs.utils import log_audit_event
from .models import PuppetNode
from .services import is_puppet_configured, sync_puppet_nodes


class PuppetNodeListView(APIView):
    permission_classes = (IsViewerOrAbove,)

    def get(self, request):
        nodes = list(
            PuppetNode.objects.order_by('certname').values(
                'id', 'certname', 'environment', 'status',
                'failed_resources', 'is_connected', 'last_run_at', 'updated_at'
            )
        )
        return Response({
            'puppet_configured': is_puppet_configured(),
            'results': nodes,
        })


class PuppetSyncView(APIView):
    permission_classes = (IsDevOpsOrAdmin,)

    def post(self, request):
        result = sync_puppet_nodes()
        log_audit_event(
            user=request.user,
            action='PUPPET_NODES_SYNC',
            resource_type='puppet_manager.PuppetNode',
            resource_id='puppetdb',
            status=AuditLog.Status.SUCCESS if result['ok'] else AuditLog.Status.FAILURE,
            details=result,
            request=request,
        )
        if not result['ok']:
            return Response(result, status=status.HTTP_400_BAD_REQUEST)
        return Response(result, status=status.HTTP_200_OK)
