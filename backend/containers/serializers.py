from rest_framework import serializers


class ContainerActionSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=('start', 'stop', 'restart'))


class SampleImageBuildSerializer(serializers.Serializer):
    tag = serializers.RegexField(regex=r'^[a-zA-Z0-9._-]{1,32}$', default='1.0.0')
