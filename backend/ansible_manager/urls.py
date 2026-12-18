from django.urls import path
from .views import (
    AnsibleExecuteView,
    AnsibleJobDetailView,
    AnsibleJobListView,
    AnsiblePlaybookListView,
)

urlpatterns = [
    path('playbooks/', AnsiblePlaybookListView.as_view(), name='ansible-playbooks'),
    path('jobs/', AnsibleJobListView.as_view(), name='ansible-jobs'),
    path('jobs/<int:pk>/', AnsibleJobDetailView.as_view(), name='ansible-job-detail'),
    path('execute/', AnsibleExecuteView.as_view(), name='ansible-execute'),
]
