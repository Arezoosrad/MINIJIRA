from rest_framework import serializers

from apps.organizations.models import Organization, Membership
from apps.users.serializers import UserBriefSerializer


class MembershipSerializer(serializers.ModelSerializer):
    user_detail = UserBriefSerializer(
        source="user",
        read_only=True
    )

    organization_detail = serializers.SerializerMethodField(
        read_only=True
    )

    class Meta:
        model = Membership
        fields = [
            "id",
            "user",
            "user_detail",
            "organization",
            "organization_detail",
            "role",
            "joined_at",
        ]

        read_only_fields = [
            "id",
            "joined_at",
            "user_detail",
            "organization_detail",
        ]

    def get_organization_detail(self, obj):
        return {
            "id": obj.organization.id,
            "name": obj.organization.name,
            "slug": obj.organization.slug,
        }


class OrganizationSerializer(serializers.ModelSerializer):
    owner_detail = UserBriefSerializer(
        source="owner",
        read_only=True
    )

    members_count = serializers.IntegerField(
        source="members.count",
        read_only=True
    )

    class Meta:
        model = Organization
        fields = [
            "id",
            "name",
            "slug",
            "owner",
            "owner_detail",
            "plan",
            "members_count",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "owner",
            "owner_detail",
            "members_count",
            "created_at",
            "updated_at",
        ]

    def create(self, validated_data):
        request = self.context["request"]

        organization = Organization.objects.create(
            owner=request.user,
            **validated_data
        )

        Membership.objects.create(
            user=request.user,
            organization=organization,
            role="admin",
        )

        return organization


class OrganizationDetailSerializer(
    serializers.ModelSerializer
):
    owner_detail = UserBriefSerializer(
        source="owner",
        read_only=True
    )

    memberships = MembershipSerializer(
        many=True,
        read_only=True
    )

    members_count = serializers.IntegerField(
        source="members.count",
        read_only=True
    )

    projects_count = serializers.IntegerField(
        source="projects.count",
        read_only=True
    )

    class Meta:
        model = Organization
        fields = [
            "id",
            "name",
            "slug",
            "owner",
            "owner_detail",
            "plan",
            "members_count",
            "projects_count",
            "memberships",
            "created_at",
            "updated_at",
        ]

        read_only_fields = fields


class MembershipCreateSerializer(
    serializers.ModelSerializer
):
    class Meta:
        model = Membership
        fields = [
            "id",
            "user",
            "organization",
            "role",
            "joined_at",
        ]

        read_only_fields = [
            "id",
            "joined_at",
        ]