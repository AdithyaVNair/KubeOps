from django.db import models


class DockerContainer(models.Model):
    container_id = models.CharField(max_length=64, unique=True, db_index=True)
    name = models.CharField(max_length=128)
    image = models.CharField(max_length=255)
    status = models.CharField(max_length=64, default='unknown')
    host_name = models.CharField(max_length=128, default='local')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"{self.name} ({self.image}) - {self.status}"
