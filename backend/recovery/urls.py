from django.urls import path
from .views import ExecuteRecoveryView, IncidentListView, ScanK8sIncidentsView

urlpatterns = [
    path('incidents/', IncidentListView.as_view(), name='recovery-incidents'),
    path('scan-k8s/', ScanK8sIncidentsView.as_view(), name='recovery-scan-k8s'),
    path('execute/', ExecuteRecoveryView.as_view(), name='recovery-execute'),
]
