from django.contrib import admin

# Register your models here.
from django.contrib import admin

from apps.attachments.models import Attachment


@admin.register(Attachment)
class AttachmentAdmin(admin.ModelAdmin):
    list_display = (
        "filename",
        "task",
        "uploaded_by",
        "file_size",
        "content_type",
        "created_at",
    )

    list_filter = (
        "content_type",
        "created_at",
    )

    search_fields = (
        "filename",
        "uploaded_by__username",
        "uploaded_by__email",
        "task__title",
    )

    readonly_fields = (
        "filename",
        "file_size",
        "content_type",
        "created_at",
    )