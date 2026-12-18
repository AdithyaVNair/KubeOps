from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsDevOpsOrAdmin, IsViewerOrAbove
from audit_logs.models import AuditLog
from audit_logs.utils import log_audit_event
from .serializers import DeployWorkloadSerializer, ScaleDeploymentSerializer
from .services import (
    delete_pod,
    deploy_workload,
    get_cluster_overview,
    get_pod_logs,
    scale_deployment,
)


class KubernetesOverviewView(APIView):
    permission_classes = (IsViewerOrAbove,)

    def get(self, request):
        return Response(get_cluster_overview())


class KubernetesNodesView(APIView):
    permission_classes = (IsViewerOrAbove,)

    def get(self, request):
        data = get_cluster_overview()
        return Response({
            'k8s_available': data['k8s_available'],
            'error': data.get('error'),
            'results': data['nodes'],
        })


class KubernetesPodsView(APIView):
    permission_classes = (IsViewerOrAbove,)

    def get(self, request):
        data = get_cluster_overview()
        return Response({
            'k8s_available': data['k8s_available'],
            'error': data.get('error'),
            'results': data['pods'],
        })


class KubernetesDeployView(APIView):
    permission_classes = (IsDevOpsOrAdmin,)

    def post(self, request):
        ser = DeployWorkloadSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        result = deploy_workload(user=request.user, **ser.validated_data)

        log_audit_event(
            user=request.user,
            action='K8S_DEPLOY',
            resource_type='kubernetes.Deployment',
            resource_id=f"{ser.validated_data['namespace']}/{ser.validated_data['app_name']}",
            status=AuditLog.Status.SUCCESS if result['ok'] else AuditLog.Status.FAILURE,
            details=result,
            request=request,
        )
        if not result['ok']:
            return Response(result, status=status.HTTP_400_BAD_REQUEST)
        return Response(result, status=status.HTTP_201_CREATED)


class KubernetesScaleView(APIView):
    permission_classes = (IsDevOpsOrAdmin,)

    def post(self, request):
        ser = ScaleDeploymentSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        result = scale_deployment(**ser.validated_data)

        log_audit_event(
            user=request.user,
            action='K8S_SCALE',
            resource_type='kubernetes.Deployment',
            resource_id=f"{ser.validated_data['namespace']}/{ser.validated_data['name']}",
            status=AuditLog.Status.SUCCESS if result['ok'] else AuditLog.Status.FAILURE,
            details=result,
            request=request,
        )
        if not result['ok']:
            return Response(result, status=status.HTTP_400_BAD_REQUEST)
        return Response(result)


class KubernetesPodDeleteView(APIView):
    permission_classes = (IsDevOpsOrAdmin,)

    def post(self, request, namespace: str, name: str):
        result = delete_pod(namespace=namespace, name=name)
        log_audit_event(
            user=request.user,
            action='K8S_POD_DELETE',
            resource_type='kubernetes.Pod',
            resource_id=f'{namespace}/{name}',
            status=AuditLog.Status.SUCCESS if result['ok'] else AuditLog.Status.FAILURE,
            details=result,
            request=request,
        )
        if not result['ok']:
            return Response(result, status=status.HTTP_400_BAD_REQUEST)
        return Response(result)


class KubernetesPodLogsView(APIView):
    permission_classes = (IsViewerOrAbove,)

    def get(self, request, namespace: str, name: str):
        tail = int(request.query_params.get('tail', 100))
        result = get_pod_logs(namespace=namespace, name=name, tail=tail)
        if not result['ok']:
            return Response(result, status=status.HTTP_400_BAD_REQUEST)
        return Response(result)
