from django.contrib import admin

# Register your models here.
from django.contrib import admin

from .models import ActivityLog


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "actor",
        "action",
        "content_type",
        "object_id",
        "created_at",
    ]

    list_filter = [
        "action",
        "content_type",
        "created_at",
    ]

    search_fields = [
        "actor__username",
        "actor__email",
        "description",
        "object_id",
    ]

    readonly_fields = [
        "actor",
        "action",
        "content_type",
        "object_id",
        "description",
        "changes",
        "metadata",
        "created_at",
        "updated_at",
    ]

    ordering = ["-created_at"]