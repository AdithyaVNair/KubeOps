from django.urls import path
from .views import MonitoringHostsView, MonitoringServicesView, MonitoringSyncView

urlpatterns = [
    path('hosts/', MonitoringHostsView.as_view(), name='monitoring-hosts'),
    path('services/', MonitoringServicesView.as_view(), name='monitoring-services'),
    path('sync/', MonitoringSyncView.as_view(), name='monitoring-sync'),
]
