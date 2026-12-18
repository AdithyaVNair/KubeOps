from django.db import models


class PuppetNode(models.Model):
    class Status(models.TextChoices):
        COMPLIANT = 'COMPLIANT', 'Compliant'
        CHANGED = 'CHANGED', 'Changed'
        FAILED = 'FAILED', 'Failed'
        UNKNOWN = 'UNKNOWN', 'Unknown'

    certname = models.CharField(max_length=128, unique=True, db_index=True)
    environment = models.CharField(max_length=64, default='production')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.UNKNOWN)
    failed_resources = models.PositiveIntegerField(default=0)
    is_connected = models.BooleanField(default=False)
    last_run_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"{self.certname} ({self.status})"
