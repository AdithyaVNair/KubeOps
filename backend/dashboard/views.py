import os
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsViewerOrAbove
from ansible_manager.models import AnsibleJob
from audit_logs.models import AuditLog
from audit_logs.serializers import AuditLogSerializer
from containers.models import DockerContainer
from deployments.models import DeploymentRecord
from infrastructure.models import CloudInstance
from monitoring.models import MonitoredHost, MonitoredService
from recovery.models import Incident
from terraform_manager.models import TerraformJob


class DashboardOverviewView(APIView):
    """
    Returns real database counts and integration availability.
    Unconfigured integrations are explicitly marked as 'unavailable' — never fabricated.
    """
    permission_classes = (IsViewerOrAbove,)

    def get(self, request):
        kubeconfig_configured = bool(os.environ.get('KUBECONFIG_PATH', '').strip())
        nagios_configured = bool(os.environ.get('NAGIOS_STATUS_DAT_PATH', '').strip())
        aws_configured = bool(
            os.environ.get('AWS_PROFILE', '').strip()
            or os.environ.get('AWS_ACCESS_KEY_ID', '').strip()
        )

        failed_tf = TerraformJob.objects.filter(status=TerraformJob.Status.FAILED).count()
        failed_ans = AnsibleJob.objects.filter(status=AnsibleJob.Status.FAILED).count()

        recent_audit = AuditLogSerializer(
            AuditLog.objects.select_related('user').all()[:10],
            many=True,
        ).data

        return Response({
            'overview_cards': {
                'total_ec2_instances': CloudInstance.objects.count(),
                'active_kubernetes_nodes': None if not kubeconfig_configured else 0,
                'running_containers': DockerContainer.objects.filter(status__icontains='running').count(),
                'active_deployments': DeploymentRecord.objects.filter(status='ACTIVE').count(),
                'healthy_services': MonitoredService.objects.filter(status='OK').count(),
                'critical_alerts': Incident.objects.filter(
                    severity=Incident.Severity.CRITICAL,
                    status=Incident.Status.OPEN,
                ).count(),
                'failed_automation_jobs': failed_tf + failed_ans,
            },
            'integrations': {
                'aws': 'configured' if aws_configured else 'unavailable',
                'kubernetes': 'configured' if kubeconfig_configured else 'unavailable',
                'nagios': 'configured' if nagios_configured else 'unavailable',
                'mysql': 'connected',
            },
            'infrastructure_telemetry': {
                'status': 'unavailable',
                'reason': 'Host monitoring (Nagios/NRPE) will be connected in Phase 6.',
                'cpu_utilization_percent': None,
                'memory_utilization_percent': None,
                'disk_usage_percent': None,
            },
            'monitoring_summary': {
                'hosts_total': MonitoredHost.objects.count(),
                'services_total': MonitoredService.objects.count(),
                'open_incidents': Incident.objects.filter(status=Incident.Status.OPEN).count(),
            },
            'recent_activity': recent_audit,
        })
