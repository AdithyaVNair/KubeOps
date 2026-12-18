from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsDevOpsOrAdmin, IsViewerOrAbove
from audit_logs.models import AuditLog
from audit_logs.utils import log_audit_event
from .models import Incident
from .serializers import ExecuteRecoverySerializer, IncidentSerializer, RecoveryActionSerializer
from .services import RECOVERY_POLICIES, execute_recovery_policy, scan_k8s_for_incidents


class IncidentListView(APIView):
    permission_classes = (IsViewerOrAbove,)

    def get(self, request):
        incidents = Incident.objects.prefetch_related('recovery_actions').all()[:50]
        return Response({
            'policies': [{'key': k, **v} for k, v in RECOVERY_POLICIES.items()],
            'results': IncidentSerializer(incidents, many=True).data,
        })


class ScanK8sIncidentsView(APIView):
    permission_classes = (IsDevOpsOrAdmin,)

    def post(self, request):
        result = scan_k8s_for_incidents()
        log_audit_event(
            user=request.user,
            action='RECOVERY_SCAN_K8S',
            resource_type='recovery.Incident',
            resource_id='k3s',
            status=AuditLog.Status.SUCCESS if result['ok'] else AuditLog.Status.FAILURE,
            details=result,
            request=request,
        )
        if not result['ok']:
            return Response(result, status=status.HTTP_400_BAD_REQUEST)
        return Response(result)


class ExecuteRecoveryView(APIView):
    permission_classes = (IsDevOpsOrAdmin,)

    def post(self, request):
        ser = ExecuteRecoverySerializer(data=request.data)
        ser.is_valid(raise_exception=True)

        incident = get_object_or_404(Incident, id=ser.validated_data['incident_id'])
        action = execute_recovery_policy(
            user=request.user,
            incident=incident,
            policy_name=ser.validated_data['policy_name'],
            namespace=ser.validated_data['namespace'],
            deployment_name=ser.validated_data.get('deployment_name', ''),
        )

        log_audit_event(
            user=request.user,
            action='RECOVERY_EXECUTE',
            resource_type='recovery.RecoveryAction',
            resource_id=str(action.id),
            status=AuditLog.Status.SUCCESS if action.status == 'SUCCESS' else AuditLog.Status.FAILURE,
            details={
                'incident_id': incident.id,
                'policy_name': action.policy_name,
                'result': action.result_details,
            },
            request=request,
        )
        return Response(RecoveryActionSerializer(action).data, status=status.HTTP_200_OK)
