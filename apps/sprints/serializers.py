from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied

from apps.sprints.models import Sprint


class SprintSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(
        source="get_status_display",
        read_only=True,
    )

    tasks_count = serializers.IntegerField(
        source="tasks.count",
        read_only=True,
    )

    completed_tasks_count = serializers.SerializerMethodField()

    class Meta:
        model = Sprint

        fields = [
            "id",
            "project",
            "name",
            "goal",
            "start_date",
            "end_date",
            "status",
            "status_display",
            "tasks_count",
            "completed_tasks_count",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "status_display",
            "tasks_count",
            "completed_tasks_count",
            "created_at",
            "updated_at",
        ]

    def validate_name(self, value):
        value = value.strip()

        if len(value) < 2:
            raise serializers.ValidationError(
                "نام Sprint باید حداقل ۲ کاراکتر باشد."
            )

        return value

    def validate(self, attrs):
        start_date = attrs.get(
            "start_date",
            self.instance.start_date if self.instance else None,
        )

        end_date = attrs.get(
            "end_date",
            self.instance.end_date if self.instance else None,
        )

        if (
            start_date is not None
            and end_date is not None
            and end_date <= start_date
        ):
            raise serializers.ValidationError(
                "تاریخ پایان Sprint باید بعد از تاریخ شروع باشد."
            )

        project = attrs.get("project")

        if project:
            request = self.context.get("request")

            if (
                request
                and request.user.is_authenticated
                and not project.organization.members.filter(
                    id=request.user.id
                ).exists()
            ):
                raise PermissionDenied(
                    "You are not a member of this organization."
                )

        return attrs

    def get_completed_tasks_count(self, obj):
        return obj.tasks.filter(
            is_done=True
        ).count()