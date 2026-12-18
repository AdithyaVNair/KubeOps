from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsDevOpsOrAdmin, IsViewerOrAbove
from audit_logs.models import AuditLog
from audit_logs.utils import log_audit_event
from infrastructure.services import is_aws_configured
from .models import TerraformJob
from .serializers import (
    TerraformDestroySerializer,
    TerraformJobSerializer,
    TerraformPlanApplySerializer,
    TerraformWorkspaceSerializer,
)
from .services import COST_ESTIMATES, is_terraform_installed, launch_terraform_job


class TerraformPreflightView(APIView):
    permission_classes = (IsViewerOrAbove,)

    def get(self, request):
        return Response({
            'terraform_installed': is_terraform_installed(),
            'aws_configured': is_aws_configured(),
            'cost_estimates_usd': COST_ESTIMATES,
        })


class TerraformJobListView(generics.ListAPIView):
    queryset = TerraformJob.objects.select_related('started_by').all()
    serializer_class = TerraformJobSerializer
    permission_classes = (IsViewerOrAbove,)


class TerraformJobDetailView(generics.RetrieveAPIView):
    queryset = TerraformJob.objects.select_related('started_by').all()
    serializer_class = TerraformJobSerializer
    permission_classes = (IsViewerOrAbove,)


class TerraformInitView(APIView):
    permission_classes = (IsDevOpsOrAdmin,)

    def post(self, request):
        ser = TerraformWorkspaceSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        ws = ser.validated_data['workspace']

        job = launch_terraform_job(
            user=request.user,
            operation=TerraformJob.Operation.INIT,
            workspace=ws,
        )
        log_audit_event(
            user=request.user,
            action='TERRAFORM_INIT',
            resource_type='terraform_manager.TerraformJob',
            resource_id=str(job.id),
            status=AuditLog.Status.SUCCESS,
            details={'workspace': ws},
            request=request,
        )
        return Response(TerraformJobSerializer(job).data, status=status.HTTP_202_ACCEPTED)


class TerraformPlanView(APIView):
    permission_classes = (IsDevOpsOrAdmin,)

    def post(self, request):
        ser = TerraformPlanApplySerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        data = dict(ser.validated_data)
        ws = data.pop('workspace')
        data.pop('confirm_billable', None)

        job = launch_terraform_job(
            user=request.user,
            operation=TerraformJob.Operation.PLAN,
            workspace=ws,
            tfvars=data,
        )
        log_audit_event(
            user=request.user,
            action='TERRAFORM_PLAN',
            resource_type='terraform_manager.TerraformJob',
            resource_id=str(job.id),
            status=AuditLog.Status.SUCCESS,
            details={'workspace': ws, 'instance_type': data['instance_type']},
            request=request,
        )
        return Response(TerraformJobSerializer(job).data, status=status.HTTP_202_ACCEPTED)


class TerraformApplyView(APIView):
    permission_classes = (IsDevOpsOrAdmin,)

    def post(self, request):
        ser = TerraformPlanApplySerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        data = dict(ser.validated_data)
        if not data.pop('confirm_billable', False):
            return Response(
                {'detail': 'Explicit confirmation required: set confirm_billable=true before provisioning AWS resources.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        ws = data.pop('workspace')
        job = launch_terraform_job(
            user=request.user,
            operation=TerraformJob.Operation.APPLY,
            workspace=ws,
            tfvars=data,
        )
        log_audit_event(
            user=request.user,
            action='TERRAFORM_APPLY',
            resource_type='terraform_manager.TerraformJob',
            resource_id=str(job.id),
            status=AuditLog.Status.SUCCESS,
            details={'workspace': ws, 'instance_type': data['instance_type']},
            request=request,
        )
        return Response(TerraformJobSerializer(job).data, status=status.HTTP_202_ACCEPTED)


class TerraformDestroyView(APIView):
    permission_classes = (IsDevOpsOrAdmin,)

    def post(self, request):
        ser = TerraformDestroySerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        if not ser.validated_data['confirm_destroy']:
            return Response(
                {'detail': 'Explicit confirmation required: set confirm_destroy=true before destroying AWS resources.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        ws = ser.validated_data['workspace']
        job = launch_terraform_job(
            user=request.user,
            operation=TerraformJob.Operation.DESTROY,
            workspace=ws,
        )
        log_audit_event(
            user=request.user,
            action='TERRAFORM_DESTROY',
            resource_type='terraform_manager.TerraformJob',
            resource_id=str(job.id),
            status=AuditLog.Status.SUCCESS,
            details={'workspace': ws},
            request=request,
        )
        return Response(TerraformJobSerializer(job).data, status=status.HTTP_202_ACCEPTED)
