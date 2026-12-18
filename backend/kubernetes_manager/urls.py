from django.urls import path
from .views import (
    KubernetesDeployView,
    KubernetesNodesView,
    KubernetesOverviewView,
    KubernetesPodDeleteView,
    KubernetesPodLogsView,
    KubernetesPodsView,
    KubernetesScaleView,
)

urlpatterns = [
    path('overview/', KubernetesOverviewView.as_view(), name='k8s-overview'),
    path('nodes/', KubernetesNodesView.as_view(), name='k8s-nodes'),
    path('pods/', KubernetesPodsView.as_view(), name='k8s-pods'),
    path('pods/<str:namespace>/<str:name>/logs/', KubernetesPodLogsView.as_view(), name='k8s-pod-logs'),
    path('pods/<str:namespace>/<str:name>/delete/', KubernetesPodDeleteView.as_view(), name='k8s-pod-delete'),
    path('deployments/', KubernetesDeployView.as_view(), name='k8s-deploy'),
    path('scale/', KubernetesScaleView.as_view(), name='k8s-scale'),
]
