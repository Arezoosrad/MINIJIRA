from django.contrib import admin

from apps.workflows.models import (
    Workflow,
    WorkflowStatus,
    WorkflowTransition,
)


class WorkflowStatusInline(admin.TabularInline):
    model = WorkflowStatus
    extra = 0


class WorkflowTransitionInline(admin.TabularInline):
    model = WorkflowTransition
    extra = 0


@admin.register(Workflow)
class WorkflowAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "project",
        "is_active",
        "created_at",
    )

    list_filter = (
        "is_active",
        "created_at",
    )

    search_fields = (
        "name",
        "project__name",
    )

    readonly_fields = (
        "id",
        "created_at",
        "updated_at",
    )

    inlines = [
        WorkflowStatusInline,
        WorkflowTransitionInline,
    ]


@admin.register(WorkflowStatus)
class WorkflowStatusAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "workflow",
        "key",
        "position",
        "is_initial",
        "is_final",
    )

    list_filter = (
        "is_initial",
        "is_final",
        "workflow",
    )

    search_fields = (
        "name",
        "key",
        "workflow__name",
    )

    ordering = (
        "workflow",
        "position",
    )


@admin.register(WorkflowTransition)
class WorkflowTransitionAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "workflow",
        "from_status",
        "to_status",
        "is_active",
    )

    list_filter = (
        "is_active",
        "workflow",
    )

    search_fields = (
        "name",
        "workflow__name",
        "from_status__name",
        "to_status__name",
    )