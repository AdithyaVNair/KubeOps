from django.conf import settings
from django.db import models


class DeploymentRecord(models.Model):
    app_name = models.CharField(max_length=128, db_index=True)
    image = models.CharField(max_length=255)
    namespace = models.CharField(max_length=64, default='default')
    replicas = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=32, default='PENDING')
    deployed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='deployments',
    )
    deployed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('-deployed_at',)

    def __str__(self) -> str:
        return f"{self.namespace}/{self.app_name} ({self.image})"
