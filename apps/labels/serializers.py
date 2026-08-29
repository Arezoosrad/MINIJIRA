from rest_framework import serializers

from apps.labels.models import Label


class LabelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Label
        fields = [
            "id",
            "name",
            "color",
            "organization",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]

    def validate_name(self, value):
        value = value.strip()

        if len(value) < 2:
            raise serializers.ValidationError(
                "نام برچسب باید حداقل ۲ کاراکتر باشد."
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