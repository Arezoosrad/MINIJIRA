from django.contrib import admin

from apps.issue_types.models import IssueType


@admin.register(IssueType)
class IssueTypeAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "type",
        "organization",
        "is_active",
        "created_at",
    )

    list_filter = (
        "type",
        "is_active",
        "organization",
    )

    search_fields = (
        "name",
        "description",
        "organization__name",
    )

    ordering = (
        "organization",
        "name",
    )

    readonly_fields = (
        "id",
        "created_at",
        "updated_at",
    )