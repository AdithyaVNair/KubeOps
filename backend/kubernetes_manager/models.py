from django.db import models


class KubernetesPodRecord(models.Model):
    name = models.CharField(max_length=128, db_index=True)
    namespace = models.CharField(max_length=64, default='default', db_index=True)
    node_name = models.CharField(max_length=128, blank=True, default='')
    phase = models.CharField(max_length=32, default='Unknown')
    restarts = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('name', 'namespace')

    def __str__(self) -> str:
        return f"{self.namespace}/{self.name} ({self.phase})"
