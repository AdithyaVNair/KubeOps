from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsDevOpsOrAdmin, IsViewerOrAbove
from audit_logs.models import AuditLog
from audit_logs.utils import log_audit_event
from .models import AnsibleJob
from .serializers import AnsibleExecuteSerializer, AnsibleJobSerializer
from .services import (
    ALLOWED_PLAYBOOKS,
    is_ansible_installed,
    is_ssh_key_configured,
    launch_ansible_job,
)


class AnsiblePlaybookListView(APIView):
    permission_classes = (IsViewerOrAbove,)

    def get(self, request):
        playbooks = [
            {'key': k, **v} for k, v in ALLOWED_PLAYBOOKS.items()
        ]
        return Response({
            'ansible_installed': is_ansible_installed(),
            'ssh_key_configured': is_ssh_key_configured(),
            'playbooks': playbooks,
        })


class AnsibleJobListView(generics.ListAPIView):
    queryset = AnsibleJob.objects.select_related('started_by').all()
    serializer_class = AnsibleJobSerializer
    permission_classes = (IsViewerOrAbove,)


class AnsibleJobDetailView(generics.RetrieveAPIView):
    queryset = AnsibleJob.objects.select_related('started_by').all()
    serializer_class = AnsibleJobSerializer
    permission_classes = (IsViewerOrAbove,)


class AnsibleExecuteView(APIView):
    permission_classes = (IsDevOpsOrAdmin,)

    def post(self, request):
        ser = AnsibleExecuteSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        playbook_key = ser.validated_data['playbook']
        target_host = ser.validated_data['target_host']

        job = launch_ansible_job(
            user=request.user,
            playbook_key=playbook_key,
            target_host=target_host,
        )
        log_audit_event(
            user=request.user,
            action='ANSIBLE_EXECUTE',
            resource_type='ansible_manager.AnsibleJob',
            resource_id=str(job.id),
            status=AuditLog.Status.SUCCESS,
            details={'playbook': playbook_key, 'target_host': target_host},
            request=request,
        )
        return Response(AnsibleJobSerializer(job).data, status=status.HTTP_202_ACCEPTED)
