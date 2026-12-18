from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsDevOpsOrAdmin, IsViewerOrAbove
from audit_logs.models import AuditLog
from audit_logs.utils import log_audit_event
from .models import MonitoredHost, MonitoredService
from .services import is_nagios_configured, sync_nagios_status


class MonitoringHostsView(APIView):
    permission_classes = (IsViewerOrAbove,)

    def get(self, request):
        hosts = list(
            MonitoredHost.objects.order_by('hostname').values(
                'id', 'hostname', 'address', 'status', 'last_check', 'plugin_output'
            )
        )
        return Response({
            'nagios_configured': is_nagios_configured(),
            'results': hosts,
        })


class MonitoringServicesView(APIView):
    permission_classes = (IsViewerOrAbove,)

    def get(self, request):
        services = list(
            MonitoredService.objects.select_related('host').order_by('host__hostname', 'service_name').values(
                'id', 'host__hostname', 'service_name', 'status', 'last_check', 'plugin_output'
            )
        )
        return Response({
            'nagios_configured': is_nagios_configured(),
            'results': services,
        })


class MonitoringSyncView(APIView):
    permission_classes = (IsDevOpsOrAdmin,)

    def post(self, request):
        result = sync_nagios_status()
        log_audit_event(
            user=request.user,
            action='NAGIOS_STATUS_SYNC',
            resource_type='monitoring.MonitoredService',
            resource_id='nagios',
            status=AuditLog.Status.SUCCESS if result['ok'] else AuditLog.Status.FAILURE,
            details=result,
            request=request,
        )
        if not result['ok']:
            return Response(result, status=status.HTTP_400_BAD_REQUEST)
        return Response(result)
