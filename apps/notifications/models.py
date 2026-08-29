from django.db import models

# Create your models here.
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.db import models

from apps.core.models import BaseModel
from apps.users.models import User


class NotificationType(models.TextChoices):
    TASK_ASSIGNED = "task_assigned", "Task Assigned"
    TASK_UPDATED = "task_updated", "Task Updated"
    TASK_COMMENTED = "task_commented", "Task Commented"
    TASK_STATUS_CHANGED = "task_status_changed", "Task Status Changed"
    TASK_DUE = "task_due", "Task Due"
    PROJECT_INVITATION = "project_invitation", "Project Invitation"
    SPRINT_STARTED = "sprint_started", "Sprint Started"
    SPRINT_COMPLETED = "sprint_completed", "Sprint Completed"
    MENTIONED = "mentioned", "Mentioned"
    SYSTEM = "system", "System"


class Notification(BaseModel):
    recipient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="notifications",
    )

    actor = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="triggered_notifications",
    )

    notification_type = models.CharField(
        max_length=50,
        choices=NotificationType.choices,
    )

    title = models.CharField(
        max_length=200,
    )

    message = models.TextField()

    is_read = models.BooleanField(
        default=False,
    )

    read_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    content_type = models.ForeignKey(
        ContentType,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="notifications",
    )

    object_id = models.CharField(
        max_length=100,
        null=True,
        blank=True,
    )

    target = GenericForeignKey(
        "content_type",
        "object_id",
    )

    metadata = models.JSONField(
        default=dict,
        blank=True,
    )

    class Meta:
        verbose_name = "اعلان"
        verbose_name_plural = "اعلان‌ها"
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["recipient", "-created_at"],
            ),
            models.Index(
                fields=["recipient", "is_read"],
            ),
            models.Index(
                fields=["notification_type", "-created_at"],
            ),
            models.Index(
                fields=["content_type", "object_id"],
            ),
        ]

    def __str__(self):
        return f"{self.recipient.username} - {self.title}"