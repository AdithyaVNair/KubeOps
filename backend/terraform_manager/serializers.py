import ipaddress
import re
from rest_framework import serializers

from .models import TerraformJob
from .services import ALLOWED_INSTANCE_TYPES, WORKSPACE_RE


class TerraformJobSerializer(serializers.ModelSerializer):
    started_by_username = serializers.CharField(source='started_by.username', read_only=True, default='system')

    class Meta:
        model = TerraformJob
        fields = (
            'id',
            'operation',
            'workspace',
            'status',
            'started_by_username',
            'started_at',
            'completed_at',
            'output_logs',
            'error_details',
        )


class TerraformWorkspaceSerializer(serializers.Serializer):
    workspace = serializers.CharField(default='default', max_length=32)

    def validate_workspace(self, value: str) -> str:
        if not WORKSPACE_RE.match(value):
            raise serializers.ValidationError('Workspace must be 1-32 alphanumeric, dash, or underscore chars.')
        return value


class TerraformPlanApplySerializer(TerraformWorkspaceSerializer):
    aws_region = serializers.CharField(default='ap-southeast-2', max_length=32)
    environment = serializers.CharField(default='dev', max_length=32)
    instance_name = serializers.CharField(default='kubeops-k3s-node-01', max_length=64)
    instance_type = serializers.ChoiceField(choices=ALLOWED_INSTANCE_TYPES, default='t3.small')
    root_volume_size_gb = serializers.IntegerField(default=20, min_value=10, max_value=30)
    allowed_ssh_cidr = serializers.CharField()
    allowed_control_plane_cidr = serializers.CharField()
    existing_key_name = serializers.CharField(required=False, allow_blank=True, default='')
    confirm_billable = serializers.BooleanField(default=False)

    def _validate_restricted_cidr(self, value: str) -> str:
        if value.strip() == '0.0.0.0/0':
            raise serializers.ValidationError('Security policy blocks 0.0.0.0/0 for SSH/Control Plane access.')
        try:
            ipaddress.ip_network(value.strip(), strict=False)
        except ValueError as exc:
            raise serializers.ValidationError(f'Invalid CIDR: {exc}')
        return value.strip()

    def validate_allowed_ssh_cidr(self, value: str) -> str:
        return self._validate_restricted_cidr(value)

    def validate_allowed_control_plane_cidr(self, value: str) -> str:
        return self._validate_restricted_cidr(value)

    def validate_instance_name(self, value: str) -> str:
        if not re.match(r'^[a-zA-Z0-9_-]{1,64}$', value):
            raise serializers.ValidationError('Invalid instance_name format.')
        return value


class TerraformDestroySerializer(TerraformWorkspaceSerializer):
    confirm_destroy = serializers.BooleanField(default=False)
