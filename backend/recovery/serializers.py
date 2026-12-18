from rest_framework import serializers
from .models import Incident, RecoveryAction
from .services import RECOVERY_POLICIES


class RecoveryActionSerializer(serializers.ModelSerializer):
    initiated_by_username = serializers.CharField(source='initiated_by.username', read_only=True, default='system')

    class Meta:
        model = RecoveryAction
        fields = ('id', 'incident', 'policy_name', 'initiated_by_username', 'status', 'result_details', 'created_at')


class IncidentSerializer(serializers.ModelSerializer):
    recovery_actions = RecoveryActionSerializer(many=True, read_only=True)

    class Meta:
        model = Incident
        fields = (
            'id',
            'title',
            'source',
            'target_resource',
            'severity',
            'status',
            'detected_at',
            'resolved_at',
            'recovery_actions',
        )


class ExecuteRecoverySerializer(serializers.Serializer):
    incident_id = serializers.IntegerField(min_value=1)
    policy_name = serializers.ChoiceField(choices=list(RECOVERY_POLICIES.keys()))
    namespace = serializers.RegexField(regex=r'^[a-z0-9-]{1,63}$', default='kubeops-apps')
    deployment_name = serializers.RegexField(regex=r'^[a-z0-9-]{0,63}$', required=False, default='')
