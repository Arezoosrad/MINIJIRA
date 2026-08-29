from django.contrib import admin

from apps.projects.models import Project, Task, Comment


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "organization",
        "owner",
        "status",
        "deadline",
        "created_at",
    )

    list_filter = (
        "status",
        "organization",
        "created_at",
    )

    search_fields = (
        "name",
        "slug",
        "description",
    )

    prepopulated_fields = {
        "slug": ("name",),
    }

    filter_horizontal = (
        "members",
    )


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "project",
        "assignee",
        "reporter",
        "priority",
        "is_done",
        "due_date",
    )

    list_filter = (
        "priority",
        "is_done",
        "project",
    )

    search_fields = (
        "title",
        "description",
    )


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = (
        "task",
        "author",
        "created_at",
    )

    search_fields = (
        "body",
        "task__title",
    )