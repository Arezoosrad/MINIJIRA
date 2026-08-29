from django.db import models

# Create your models here.
import uuid

from django.conf import settings
from django.db import models

from apps.projects.models import Task


class Attachment(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        related_name="attachments",
    )

    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="uploaded_attachments",
    )

    file = models.FileField(
        upload_to="attachments/%Y/%m/%d/",
    )

    filename = models.CharField(
        max_length=255,
    )

    file_size = models.PositiveBigIntegerField(
        default=0,
    )

    content_type = models.CharField(
        max_length=100,
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.filename