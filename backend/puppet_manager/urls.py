from django.urls import path
from .views import PuppetNodeListView, PuppetSyncView

urlpatterns = [
    path('nodes/', PuppetNodeListView.as_view(), name='puppet-nodes'),
    path('sync/', PuppetSyncView.as_view(), name='puppet-sync'),
]
