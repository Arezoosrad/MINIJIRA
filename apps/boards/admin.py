from django.contrib import admin

from apps.boards.models import Board, BoardColumn


class BoardColumnInline(admin.TabularInline):
    model = BoardColumn
    extra = 0


@admin.register(Board)
class BoardAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "project",
        "created_at",
    )

    search_fields = (
        "name",
        "description",
        "project__name",
    )

    list_filter = (
        "project",
        "created_at",
    )

    readonly_fields = (
        "id",
        "created_at",
        "updated_at",
    )

    inlines = [
        BoardColumnInline,
    ]


@admin.register(BoardColumn)
class BoardColumnAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "board",
        "position",
    )

    list_filter = (
        "board",
    )

    search_fields = (
        "name",
        "board__name",
    )

    ordering = (
        "board",
        "position",
    )