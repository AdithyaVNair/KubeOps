from django.urls import path
from .views import InstanceListView, InstanceSyncView

urlpatterns = [
    path('instances/', InstanceListView.as_view(), name='infrastructure-instances'),
    path('sync/', InstanceSyncView.as_view(), name='infrastructure-sync'),
]
