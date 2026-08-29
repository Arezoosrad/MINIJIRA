from rest_framework import serializers

from apps.issue_types.models import IssueType


class IssueTypeSerializer(serializers.ModelSerializer):
    type_display = serializers.CharField(
        source="get_type_display",
        read_only=True,
    )

    class Meta:
        model = IssueType

        fields = [
            "id",
            "organization",
            "name",
            "description",
            "type",
            "type_display",
            "icon",
            "color",
            "is_active",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "type_display",
            "created_at",
            "updated_at",
        ]

    def validate_name(self, value):
        value = value.strip()

        if len(value) < 2:
            raise serializers.ValidationError(
                "نام نوع Issue باید حداقل ۲ کاراکتر باشد."
            )

        return value

    def validate_color(self, value):
        if not value.startswith("#") or len(value) != 7:
            raise serializers.ValidationError(
                "رنگ باید به صورت HEX باشد؛ مثال: #6366F1"
            )

        try:
            int(value[1:], 16)
        except ValueError:
            raise serializers.ValidationError(
                "رنگ HEX معتبر نیست."
            )

        return value.upper()

    def validate(self, attrs):
        organization = attrs.get("organization")

        if organization:
            request = self.context.get("request")

            if request and not organization.members.filter(
                id=request.user.id
            ).exists():
                raise serializers.ValidationError(
                    "You are not a member of this organization."
                )

        return attrs