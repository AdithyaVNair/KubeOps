import ipaddress
from rest_framework import serializers

from .models import AnsibleJob
from .services import ALLOWED_PLAYBOOKS


class AnsibleJobSerializer(serializers.ModelSerializer):
    started_by_username = serializers.CharField(source='started_by.username', read_only=True, default='system')

    class Meta:
        model = AnsibleJob
        fields = (
            'id',
            'playbook_name',
            'target_server',
            'status',
            'started_by_username',
            'failed_tasks_count',
            'duration_seconds',
            'output_logs',
            'started_at',
            'completed_at',
        )


class AnsibleExecuteSerializer(serializers.Serializer):
    playbook = serializers.ChoiceField(choices=list(ALLOWED_PLAYBOOKS.keys()))
    target_host = serializers.CharField(max_length=128)

    def validate_target_host(self, value: str) -> str:
        val = value.strip()
        try:
            ipaddress.ip_address(val)
        except ValueError:
            raise serializers.ValidationError('target_host must be a valid IPv4/IPv6 address of a managed node.')
        return val
