from django.contrib import admin
from django.http import JsonResponse
from django.urls import path, include


def root_health(request):
    return JsonResponse({'service': 'kubeops-backend', 'status': 'ok'})


urlpatterns = [
    path('', root_health, name='root-health'),
    path('admin/', admin.site.urls),
    path('api/accounts/', include('accounts.urls')),
    path('api/dashboard/', include('dashboard.urls')),
    path('api/infrastructure/', include('infrastructure.urls')),
    path('api/terraform/', include('terraform_manager.urls')),
    path('api/ansible/', include('ansible_manager.urls')),
    path('api/puppet/', include('puppet_manager.urls')),
    path('api/containers/', include('containers.urls')),
    path('api/kubernetes/', include('kubernetes_manager.urls')),
    path('api/monitoring/', include('monitoring.urls')),
    path('api/recovery/', include('recovery.urls')),
    path('api/deployments/', include('deployments.urls')),
    path('api/audit-logs/', include('audit_logs.urls')),
]
