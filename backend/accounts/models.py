from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = 'ADMIN', 'Administrator'
        DEVOPS = 'DEVOPS', 'DevOps Engineer'
        VIEWER = 'VIEWER', 'Viewer'

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.VIEWER,
        db_index=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def is_admin(self) -> bool:
        return self.role == self.Role.ADMIN or self.is_superuser

    def can_mutate_infrastructure(self) -> bool:
        return self.role in (self.Role.ADMIN, self.Role.DEVOPS) or self.is_superuser

    def __str__(self) -> str:
        return f"{self.username} ({self.role})"
