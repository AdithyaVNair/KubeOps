from django.db import models


class CloudInstance(models.Model):
    instance_id = models.CharField(max_length=64, unique=True, db_index=True)
    name = models.CharField(max_length=128)
    provider = models.CharField(max_length=32, default='aws')
    instance_type = models.CharField(max_length=32)
    region = models.CharField(max_length=32)
    availability_zone = models.CharField(max_length=32, blank=True, default='')
    public_ip = models.GenericIPAddressField(null=True, blank=True)
    private_ip = models.GenericIPAddressField(null=True, blank=True)
    state = models.CharField(max_length=32, default='unknown', db_index=True)
    estimated_hourly_usd = models.DecimalField(max_digits=8, decimal_places=4, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"{self.name} ({self.instance_id}) [{self.state}]"
