from pathlib import Path

from rest_framework import serializers

from apps.attachments.models import Attachment
from apps.users.serializers import UserBriefSerializer


class AttachmentSerializer(serializers.ModelSerializer):
    uploaded_by_detail = UserBriefSerializer(
        source="uploaded_by",
        read_only=True,
    )

    file_url = serializers.SerializerMethodField()

    class Meta:
        model = Attachment

        fields = [
            "id",
            "task",
            "file",
            "file_url",
            "filename",
            "file_size",
            "content_type",
            "uploaded_by",
            "uploaded_by_detail",
            "created_at",
        ]

        read_only_fields = [
            "id",
            "filename",
            "file_size",
            "content_type",
            "uploaded_by",
            "uploaded_by_detail",
            "created_at",
            "file_url",
        ]

    def get_file_url(self, obj):
        if not obj.file:
            return None

        request = self.context.get("request")

        if request:
            return request.build_absolute_uri(
                obj.file.url
            )

        return obj.file.url

    def validate_file(self, value):
        max_size = 10 * 1024 * 1024

        if value.size > max_size:
            raise serializers.ValidationError(
                "حجم فایل نمی‌تواند بیشتر از 10 مگابایت باشد."
            )

        allowed_extensions = {
            ".jpg",
            ".jpeg",
            ".png",
            ".gif",
            ".webp",
            ".pdf",
            ".doc",
            ".docx",
            ".xls",
            ".xlsx",
            ".txt",
            ".zip",
        }

        extension = Path(value.name).suffix.lower()

        if extension not in allowed_extensions:
            raise serializers.ValidationError(
                "نوع فایل مجاز نیست."
            )

        return value

    def validate(self, attrs):
        task = attrs.get(
            "task",
            getattr(self.instance, "task", None),
        )

        request = self.context.get("request")

        if not task:
            return attrs

        if request and request.user.is_authenticated:
            is_member = task.project.organization.members.filter(
                id=request.user.id
            ).exists()

            if not is_member:
                raise serializers.ValidationError(
                    "شما عضو سازمان این پروژه نیستید."
                )

        return attrs

    def create(self, validated_data):
        request = self.context.get("request")
        uploaded_file = validated_data["file"]

        validated_data["filename"] = uploaded_file.name
        validated_data["file_size"] = uploaded_file.size
        validated_data["content_type"] = (
            getattr(uploaded_file, "content_type", "")
            or ""
        )

        if request and request.user.is_authenticated:
            validated_data["uploaded_by"] = request.user

        return super().create(validated_data)