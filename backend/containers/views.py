from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsDevOpsOrAdmin, IsViewerOrAbove
from audit_logs.models import AuditLog
from audit_logs.utils import log_audit_event
from .serializers import ContainerActionSerializer, SampleImageBuildSerializer
from .services import (
    build_sample_image,
    get_container_logs,
    list_containers_and_images,
    perform_container_action,
)


class ContainerListView(APIView):
    permission_classes = (IsViewerOrAbove,)

    def get(self, request):
        return Response(list_containers_and_images())


class ContainerLogsView(APIView):
    permission_classes = (IsViewerOrAbove,)

    def get(self, request, container_id: str):
        tail = int(request.query_params.get('tail', 100))
        result = get_container_logs(container_id, tail=tail)
        if not result['ok']:
            return Response(result, status=status.HTTP_400_BAD_REQUEST)
        return Response(result)


class ContainerActionView(APIView):
    permission_classes = (IsDevOpsOrAdmin,)

    def post(self, request, container_id: str):
        ser = ContainerActionSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        action = ser.validated_data['action']
        result = perform_container_action(container_id, action)

        log_audit_event(
            user=request.user,
            action=f'CONTAINER_{action.upper()}',
            resource_type='containers.DockerContainer',
            resource_id=container_id,
            status=AuditLog.Status.SUCCESS if result['ok'] else AuditLog.Status.FAILURE,
            details=result,
            request=request,
        )
        if not result['ok']:
            return Response(result, status=status.HTTP_400_BAD_REQUEST)
        return Response(result)


class SampleImageBuildView(APIView):
    permission_classes = (IsDevOpsOrAdmin,)

    def post(self, request):
        ser = SampleImageBuildSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        tag = ser.validated_data['tag']
        result = build_sample_image(tag=tag)

        log_audit_event(
            user=request.user,
            action='DOCKER_IMAGE_BUILD',
            resource_type='containers.DockerImage',
            resource_id=f'kubeops-sample-app:{tag}',
            status=AuditLog.Status.SUCCESS if result['ok'] else AuditLog.Status.FAILURE,
            details={'tag': tag},
            request=request,
        )
        if not result['ok']:
            return Response(result, status=status.HTTP_400_BAD_REQUEST)
        return Response(result, status=status.HTTP_201_CREATED)
