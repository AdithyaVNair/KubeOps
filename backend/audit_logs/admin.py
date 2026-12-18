from django.contrib import admin
from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('created_at', 'user', 'action', 'resource_type', 'status', 'ip_address')
    list_filter = ('status', 'action', 'resource_type')
    readonly_fields = ('created_at',)
