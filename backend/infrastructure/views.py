import os
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsDevOpsOrAdmin, IsViewerOrAbove
from audit_logs.models import AuditLog
from audit_logs.utils import log_audit_event
from .models import CloudInstance
from .services import is_aws_configured, sync_ec2_instances


class InstanceListView(APIView):
    permission_classes = (IsViewerOrAbove,)

    def get(self, request):
        instances = list(
            CloudInstance.objects.order_by('-updated_at').values(
                'id', 'instance_id', 'name', 'provider', 'instance_type',
                'region', 'availability_zone', 'public_ip', 'private_ip',
                'state', 'estimated_hourly_usd', 'updated_at'
            )
        )
        return Response({
            'aws_configured': is_aws_configured(),
            'region': os.environ.get('AWS_REGION', 'us-east-1'),
            'results': instances,
        })


class InstanceSyncView(APIView):
    permission_classes = (IsDevOpsOrAdmin,)

    def post(self, request):
        region = request.data.get('region') or os.environ.get('AWS_REGION', 'us-east-1')
        result = sync_ec2_instances(region=region)

        log_audit_event(
            user=request.user,
            action='EC2_INVENTORY_SYNC',
            resource_type='infrastructure.CloudInstance',
            resource_id=region,
            status=AuditLog.Status.SUCCESS if result['ok'] else AuditLog.Status.FAILURE,
            details=result,
            request=request,
        )

        if not result['ok']:
            return Response(result, status=status.HTTP_400_BAD_REQUEST)
        return Response(result, status=status.HTTP_200_OK)
