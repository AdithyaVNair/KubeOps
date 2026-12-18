from django.urls import path
from .views import (
    ContainerActionView,
    ContainerListView,
    ContainerLogsView,
    SampleImageBuildView,
)

urlpatterns = [
    path('', ContainerListView.as_view(), name='containers-list'),
    path('build-sample/', SampleImageBuildView.as_view(), name='containers-build-sample'),
    path('<str:container_id>/logs/', ContainerLogsView.as_view(), name='containers-logs'),
    path('<str:container_id>/action/', ContainerActionView.as_view(), name='containers-action'),
]
