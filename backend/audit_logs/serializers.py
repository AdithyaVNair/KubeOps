from rest_framework import serializers
from .models import AuditLog


class AuditLogSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True, default='system')

    class Meta:
        model = AuditLog
        fields = (
            'id',
            'username',
            'action',
            'resource_type',
            'resource_id',
            'status',
            'details',
            'ip_address',
            'created_at',
        )
