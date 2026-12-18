from django.conf import settings
from django.db import models


class TerraformJob(models.Model):
    class Operation(models.TextChoices):
        INIT = 'init', 'Init'
        PLAN = 'plan', 'Plan'
        APPLY = 'apply', 'Apply'
        DESTROY = 'destroy', 'Destroy'

    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        RUNNING = 'RUNNING', 'Running'
        SUCCESS = 'SUCCESS', 'Success'
        FAILED = 'FAILED', 'Failed'

    operation = models.CharField(max_length=20, choices=Operation.choices)
    workspace = models.CharField(max_length=64, default='default')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING, db_index=True)
    started_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='terraform_jobs',
    )
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    output_logs = models.TextField(blank=True, default='')
    error_details = models.TextField(blank=True, default='')

    class Meta:
        ordering = ('-started_at',)

    def __str__(self) -> str:
        return f"terraform {self.operation} ({self.workspace}) - {self.status}"
