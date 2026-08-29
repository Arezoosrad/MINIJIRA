from django.contrib import admin

from apps.organizations.models import (
    Membership,
    Organization,
)


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "slug",
        "owner",
        "plan",
        "created_at",
    )

    list_filter = (
        "plan",
        "created_at",
    )

    search_fields = (
        "name",
        "slug",
        "owner__email",
    )

    prepopulated_fields = {
        "slug": ("name",)
    }

    readonly_fields = (
        "id",
        "created_at",
        "updated_at",
    )


@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "organization",
        "role",
        "joined_at",
    )

    list_filter = (
        "role",
        "joined_at",
    )

    search_fields = (
        "user__email",
        "user__username",
        "organization__name",
    )

    readonly_fields = (
        "id",
        "joined_at",
    )