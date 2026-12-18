from django.conf import settings
from django.db import models


class Incident(models.Model):
    class Severity(models.TextChoices):
        WARNING = 'WARNING', 'Warning'
        CRITICAL = 'CRITICAL', 'Critical'

    class Status(models.TextChoices):
        OPEN = 'OPEN', 'Open'
        RECOVERING = 'RECOVERING', 'Recovering'
        RESOLVED = 'RESOLVED', 'Resolved'

    title = models.CharField(max_length=200)
    source = models.CharField(max_length=64, default='nagios')
    target_resource = models.CharField(max_length=128)
    severity = models.CharField(max_length=20, choices=Severity.choices, default=Severity.CRITICAL)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN, db_index=True)
    detected_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ('-detected_at',)

    def __str__(self) -> str:
        return f"[{self.severity}] {self.title} ({self.status})"


class RecoveryAction(models.Model):
    incident = models.ForeignKey(Incident, on_delete=models.CASCADE, related_name='recovery_actions')
    policy_name = models.CharField(max_length=100)
    initiated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='recovery_actions',
    )
    status = models.CharField(max_length=20, default='PENDING')
    result_details = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.policy_name} -> {self.incident_id} ({self.status})"
