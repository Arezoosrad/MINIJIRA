from django.db import models

# Create your models here.
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.db import models

from apps.core.models import BaseModel
from apps.users.models import User


class ActivityAction(models.TextChoices):
    CREATED = "created", "Created"
    UPDATED = "updated", "Updated"
    DELETED = "deleted", "Deleted"
    ASSIGNED = "assigned", "Assigned"
    UNASSIGNED = "unassigned", "Unassigned"
    STATUS_CHANGED = "status_changed", "Status Changed"
    COMMENTED = "commented", "Commented"
    ATTACHED = "attached", "Attached"
    DETACHED = "detached", "Detached"
    STARTED = "started", "Started"
    COMPLETED = "completed", "Completed"


class ActivityLog(BaseModel):
    actor = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="activity_logs",
    )

    action = models.CharField(
        max_length=50,
        choices=ActivityAction.choices,
    )

    content_type = models.ForeignKey(
        ContentType,
        on_delete=models.CASCADE,
        related_name="activity_logs",
    )

    object_id = models.CharField(
        max_length=100,
    )

    target = GenericForeignKey(
        "content_type",
        "object_id",
    )

    description = models.TextField(
        blank=True,
    )

    changes = models.JSONField(
        default=dict,
        blank=True,
    )

    metadata = models.JSONField(
        default=dict,
        blank=True,
    )

    class Meta:
        verbose_name = "گزارش فعالیت"
        verbose_name_plural = "گزارش فعالیت‌ها"
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["content_type", "object_id"],
            ),
            models.Index(
                fields=["actor", "-created_at"],
            ),
            models.Index(
                fields=["action", "-created_at"],
            ),
        ]

    def __str__(self):
        actor = self.actor.username if self.actor else "System"
        return f"{actor} - {self.get_action_display()}"