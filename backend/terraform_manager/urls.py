from django.urls import path
from .views import (
    TerraformApplyView,
    TerraformDestroyView,
    TerraformInitView,
    TerraformJobDetailView,
    TerraformJobListView,
    TerraformPlanView,
    TerraformPreflightView,
)

urlpatterns = [
    path('preflight/', TerraformPreflightView.as_view(), name='terraform-preflight'),
    path('jobs/', TerraformJobListView.as_view(), name='terraform-jobs'),
    path('jobs/<int:pk>/', TerraformJobDetailView.as_view(), name='terraform-job-detail'),
    path('init/', TerraformInitView.as_view(), name='terraform-init'),
    path('plan/', TerraformPlanView.as_view(), name='terraform-plan'),
    path('apply/', TerraformApplyView.as_view(), name='terraform-apply'),
    path('destroy/', TerraformDestroyView.as_view(), name='terraform-destroy'),
]
