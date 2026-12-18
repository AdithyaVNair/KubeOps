from django.db import models


class MonitoredHost(models.Model):
    hostname = models.CharField(max_length=128, unique=True, db_index=True)
    address = models.GenericIPAddressField()
    status = models.CharField(max_length=20, default='UNKNOWN')
    last_check = models.DateTimeField(null=True, blank=True)
    plugin_output = models.TextField(blank=True, default='')

    def __str__(self) -> str:
        return f"{self.hostname} ({self.status})"


class MonitoredService(models.Model):
    host = models.ForeignKey(MonitoredHost, on_delete=models.CASCADE, related_name='services')
    service_name = models.CharField(max_length=128)
    status = models.CharField(max_length=20, default='UNKNOWN', db_index=True)
    last_check = models.DateTimeField(null=True, blank=True)
    plugin_output = models.TextField(blank=True, default='')

    class Meta:
        unique_together = ('host', 'service_name')

    def __str__(self) -> str:
        return f"{self.host.hostname}:{self.service_name} ({self.status})"
