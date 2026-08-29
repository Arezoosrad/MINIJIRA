from django.contrib import admin

from apps.labels.models import Label


@admin.register(Label)
class LabelAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "organization",
        "created_at",
        "updated_at",
    )

    list_filter = (
        "organization",
    )

    search_fields = (
        "name",
    )

    ordering = (
        "name",
    )