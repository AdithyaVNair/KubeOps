from rest_framework import serializers


class DeployWorkloadSerializer(serializers.Serializer):
    app_name = serializers.RegexField(regex=r'^[a-z0-9-]{2,63}$')
    image = serializers.CharField(max_length=255)
    namespace = serializers.RegexField(regex=r'^[a-z0-9-]{1,63}$', default='kubeops-apps')
    replicas = serializers.IntegerField(min_value=1, max_value=10, default=2)


class ScaleDeploymentSerializer(serializers.Serializer):
    namespace = serializers.RegexField(regex=r'^[a-z0-9-]{1,63}$')
    name = serializers.RegexField(regex=r'^[a-z0-9-]{1,63}$')
    replicas = serializers.IntegerField(min_value=1, max_value=10)
