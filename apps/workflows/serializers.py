from rest_framework import serializers

from apps.workflows.models import (
    Workflow,
    WorkflowStatus,
    WorkflowTransition,
)


class WorkflowStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkflowStatus
        fields = [
            "id",
            "workflow",
            "name",
            "key",
            "position",
            "color",
            "is_initial",
            "is_final",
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
                "نام وضعیت باید حداقل ۲ کاراکتر باشد."
            )

        return value

    def validate_color(self, value):
        if not value.startswith("#") or len(value) != 7:
            raise serializers.ValidationError(
                "رنگ باید HEX معتبر باشد."
            )

        try:
            int(value[1:], 16)
        except ValueError:
            raise serializers.ValidationError(
                "رنگ HEX معتبر نیست."
            )

        return value.upper()


class WorkflowTransitionSerializer(
    serializers.ModelSerializer
):
    from_status_name = serializers.CharField(
        source="from_status.name",
        read_only=True,
    )
    to_status_name = serializers.CharField(
        source="to_status.name",
        read_only=True,
    )

    class Meta:
        model = WorkflowTransition
        fields = [
            "id",
            "workflow",
            "name",
            "from_status",
            "from_status_name",
            "to_status",
            "to_status_name",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "from_status_name",
            "to_status_name",
            "created_at",
            "updated_at",
        ]

    def validate(self, attrs):
        workflow = attrs.get(
            "workflow",
            getattr(self.instance, "workflow", None),
        )
        from_status = attrs.get(
            "from_status",
            getattr(self.instance, "from_status", None),
        )
        to_status = attrs.get(
            "to_status",
            getattr(self.instance, "to_status", None),
        )

        if from_status and to_status:
            if from_status.workflow_id != workflow.id:
                raise serializers.ValidationError(
                    "مبدأ انتقال باید متعلق به همین workflow باشد."
                )

            if to_status.workflow_id != workflow.id:
                raise serializers.ValidationError(
                    "مقصد انتقال باید متعلق به همین workflow باشد."
                )

            if from_status == to_status:
                raise serializers.ValidationError(
                    "وضعیت مبدا و مقصد نمی‌توانند یکسان باشند."
                )

        return attrs


class WorkflowSerializer(serializers.ModelSerializer):
    statuses = WorkflowStatusSerializer(
        many=True,
        read_only=True,
    )
    transitions = WorkflowTransitionSerializer(
        many=True,
        read_only=True,
    )
    project_name = serializers.CharField(
        source="project.name",
        read_only=True,
    )

    class Meta:
        model = Workflow
        fields = [
            "id",
            "project",
            "project_name",
            "name",
            "description",
            "is_active",
            "statuses",
            "transitions",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "project_name",
            "statuses",
            "transitions",
            "created_at",
            "updated_at",
        ]

    def validate_name(self, value):
        value = value.strip()

        if len(value) < 2:
            raise serializers.ValidationError(
                "نام workflow باید حداقل ۲ کاراکتر باشد."
            )

        return value