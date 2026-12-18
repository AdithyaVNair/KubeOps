from django.conf import settings
from django.db import models


class AuditLog(models.Model):
    class Status(models.TextChoices):
        SUCCESS = 'SUCCESS', 'Success'
        FAILURE = 'FAILURE', 'Failure'
        DENIED = 'DENIED', 'Denied'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='audit_logs',
    )
    action = models.CharField(max_length=100, db_index=True)
    resource_type = models.CharField(max_length=100, db_index=True)
    resource_id = models.CharField(max_length=128, blank=True, default='')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SUCCESS)
    details = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ('-created_at',)

    def __str__(self) -> str:
        actor = self.user.username if self.user else 'system'
        return f"[{self.created_at}] {actor} -> {self.action} ({self.status})"
