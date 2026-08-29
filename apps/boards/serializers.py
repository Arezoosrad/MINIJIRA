from rest_framework import serializers

from apps.boards.models import Board, BoardColumn


class BoardColumnSerializer(serializers.ModelSerializer):
    class Meta:
        model = BoardColumn
        fields = [
            "id",
            "board",
            "name",
            "position",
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
                "نام ستون باید حداقل ۲ کاراکتر باشد."
            )

        return value


class BoardSerializer(serializers.ModelSerializer):
    columns = BoardColumnSerializer(
        many=True,
        read_only=True,
    )

    project_name = serializers.CharField(
        source="project.name",
        read_only=True,
    )

    class Meta:
        model = Board
        fields = [
            "id",
            "project",
            "project_name",
            "name",
            "description",
            "columns",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "project_name",
            "columns",
            "created_at",
            "updated_at",
        ]

    def validate_name(self, value):
        value = value.strip()

        if len(value) < 2:
            raise serializers.ValidationError(
                "نام برد باید حداقل ۲ کاراکتر باشد."
            )

        return value