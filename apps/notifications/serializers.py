from rest_framework import serializers

from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    recipient_name = serializers.CharField(
        source="recipient.username",
        read_only=True,
    )

    actor_name = serializers.CharField(
        source="actor.username",
        read_only=True,
        allow_null=True,
    )

    notification_type_display = serializers.CharField(
        source="get_notification_type_display",
        read_only=True,
    )

    target_type = serializers.SerializerMethodField()

    class Meta:
        model = Notification
        fields = [
            "id",
            "recipient",
            "recipient_name",
            "actor",
            "actor_name",
            "notification_type",
            "notification_type_display",
            "title",
            "message",
            "is_read",
            "read_at",
            "content_type",
            "object_id",
            "target_type",
            "metadata",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "recipient",
            "recipient_name",
            "actor",
            "actor_name",
            "notification_type_display",
            "target_type",
            "read_at",
            "created_at",
            "updated_at",
        ]

    def get_target_type(self, obj):
        if not obj.content_type:
            return None

        return obj.content_type.model