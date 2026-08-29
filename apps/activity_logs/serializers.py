from rest_framework import serializers

from .models import ActivityLog


class ActivityLogSerializer(serializers.ModelSerializer):
    actor_name = serializers.CharField(
        source="actor.username",
        read_only=True,
    )

    action_display = serializers.CharField(
        source="get_action_display",
        read_only=True,
    )

    target_type = serializers.SerializerMethodField()

    class Meta:
        model = ActivityLog
        fields = [
            "id",
            "actor",
            "actor_name",
            "action",
            "action_display",
            "content_type",
            "object_id",
            "target_type",
            "description",
            "changes",
            "metadata",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "actor",
            "actor_name",
            "action_display",
            "target_type",
            "created_at",
            "updated_at",
        ]

    def get_target_type(self, obj):
        return obj.content_type.model