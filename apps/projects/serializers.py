from rest_framework import serializers

from apps.projects.models import Project, Task, Comment, Status_Choices
from apps.users.models import User
from apps.users.serializers import UserBriefSerializer
from apps.labels.models import Label
from apps.issue_types.models import IssueType
from apps.sprints.models import Sprint
from apps.workflows.models import WorkflowStatus


class ProjectStatSerializer(serializers.Serializer):
    project_id = serializers.UUIDField(read_only=True)
    project_name = serializers.CharField(read_only=True)
    total_tasks = serializers.IntegerField(read_only=True)
    completed_tasks = serializers.IntegerField(read_only=True)
    completed_percentage = serializers.FloatField(read_only=True)
    overdue_tasks = serializers.IntegerField(read_only=True)
    members_count = serializers.IntegerField(read_only=True)


class ProjectSerializer(serializers.ModelSerializer):
    tasks_count = serializers.IntegerField(
        source="tasks.count",
        read_only=True,
    )
    status_display = serializers.CharField(
        source="get_status_display",
        read_only=True,
    )

    class Meta:
        model = Project
        fields = [
            "id",
            "name",
            "slug",
            "description",
            "organization",
            "owner",
            "members",
            "status",
            "status_display",
            "deadline",
            "tasks_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "owner",
            "created_at",
            "updated_at",
            "tasks_count",
            "status_display",
        ]
        extra_kwargs = {
            "description": {
                "required": False,
                "allow_blank": True,
            },
            "deadline": {
                "required": False,
                "allow_null": True,
            },
            "organization": {
                "write_only": True,
            },
        }

    def validate_name(self, value):
        value = value.strip()

        if len(value) < 3:
            raise serializers.ValidationError(
                "نام پروژه باید حداقل ۳ کاراکتر باشد."
            )

        return value

    def validate(self, attrs):
        status_value = attrs.get("status")

        if (
            status_value == Status_Choices.COMPLETED
            and not attrs.get("deadline")
            and not getattr(self.instance, "deadline", None)
        ):
            raise serializers.ValidationError(
                "پروژه تکمیل‌شده باید موعد تحویل داشته باشد."
            )

        return attrs

    def validate_organization(self, organization):
        request = self.context.get("request")

        if request and request.user.is_authenticated:
            if not organization.members.filter(
                id=request.user.id
            ).exists():
                raise serializers.ValidationError(
                    "شما عضو این سازمان نیستید."
                )

        return organization

    def create(self, validated_data):
        request = self.context.get("request")

        if request and request.user.is_authenticated:
            validated_data["owner"] = request.user

        return super().create(validated_data)

class TaskSerializer(serializers.ModelSerializer):
    assignee_detail = UserBriefSerializer(
        source="assignee",
        read_only=True,
    )

    assignee = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(is_active=True),
        required=False,
        allow_null=True,
    )

    labels = serializers.PrimaryKeyRelatedField(
        queryset=Label.objects.all(),
        many=True,
        required=False,
    )

    issue_type = serializers.PrimaryKeyRelatedField(
        queryset=IssueType.objects.filter(is_active=True),
        required=False,
        allow_null=True,
    )

    sprint = serializers.PrimaryKeyRelatedField(
        queryset=Sprint.objects.all(),
        required=False,
        allow_null=True,
    )

    status = serializers.PrimaryKeyRelatedField(
        queryset=WorkflowStatus.objects.all(),
        required=False,
        allow_null=True,
    )

    priority_label = serializers.CharField(
        source="get_priority_display",
        read_only=True,
    )

    comments_count = serializers.IntegerField(
        source="comments.count",
        read_only=True,
    )

    class Meta:
        model = Task

        fields = [
            "id",
            "title",
            "description",
            "project",

            "issue_type",
            "sprint",
            "status",

            "assignee",
            "assignee_detail",
            "reporter",

            "priority",
            "priority_label",

            "is_done",
            "due_date",
            "estimated_hours",

            "tags",
            "labels",

            "comments_count",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "reporter",
            "created_at",
            "updated_at",
            "priority_label",
            "comments_count",
        ]

    def validate_title(self, value):
        value = value.strip()

        if len(value) < 3:
            raise serializers.ValidationError(
                "عنوان تسک باید حداقل ۳ کاراکتر باشد."
            )

        return value

    def validate_estimated_hours(self, value):
        if value < 0:
            raise serializers.ValidationError(
                "ساعت تخمینی نمی‌تواند منفی باشد."
            )

        return value

    def validate(self, attrs):
        request = self.context.get("request")

        project = attrs.get(
            "project",
            getattr(self.instance, "project", None),
        )

        issue_type = attrs.get(
            "issue_type",
            getattr(self.instance, "issue_type", None),
        )

        sprint = attrs.get(
            "sprint",
            getattr(self.instance, "sprint", None),
        )

        workflow_status = attrs.get(
            "status",
            getattr(self.instance, "status", None),
        )

        if not project:
            return attrs

        #

        if request and request.user.is_authenticated:
            if not project.organization.members.filter(
                id=request.user.id
            ).exists():
                raise serializers.ValidationError(
                    "شما عضو سازمان این پروژه نیستید."
                )

        # -------------------------------------------------
        # Issue Type
        # -------------------------------------------------

        if issue_type:
            if issue_type.organization_id != project.organization_id:
                raise serializers.ValidationError({
                    "issue_type": (
                        "Issue Type باید متعلق به سازمان پروژه باشد."
                    )
                })

       

        if sprint:
            if sprint.project_id != project.id:
                raise serializers.ValidationError({
                    "sprint": (
                        "Sprint باید متعلق به همین پروژه باشد."
                    )
                })


        if workflow_status:
            if workflow_status.workflow.project_id != project.id:
                raise serializers.ValidationError({
                    "status": (
                        "وضعیت باید متعلق به Workflow همین پروژه باشد."
                    )
                })

        
        assignee = attrs.get(
            "assignee",
            getattr(self.instance, "assignee", None),
        )

        if assignee:
            if not project.members.filter(
                id=assignee.id
            ).exists():
                raise serializers.ValidationError({
                    "assignee": (
                        "کاربر انتخاب‌شده عضو این پروژه نیست."
                    )
                })

       
        labels = attrs.get("labels")

        if labels is not None:
            for label in labels:
                if label.organization_id != project.organization_id:
                    raise serializers.ValidationError({
                        "labels": (
                            "همه Labelها باید متعلق به سازمان پروژه باشند."
                        )
                    })

        return attrs

    def create(self, validated_data):
        request = self.context.get("request")

        if request and request.user.is_authenticated:
            validated_data["reporter"] = request.user

        return super().create(validated_data)

class CommentSerializer(serializers.ModelSerializer):
    author_detail = UserBriefSerializer(
        source="author",
        read_only=True,
    )

    class Meta:
        model = Comment
        fields = [
            "id",
            "task",
            "author",
            "author_detail",
            "body",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "author",
            "author_detail",
            "created_at",
            "updated_at",
        ]

    def validate_body(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "متن کامنت نمی‌تواند خالی باشد."
            )

        if len(value) < 2:
            raise serializers.ValidationError(
                "کامنت باید حداقل ۲ کاراکتر باشد."
            )

        return value

    def create(self, validated_data):
        request = self.context.get("request")

        if request and request.user.is_authenticated:
            validated_data["author"] = request.user

        return super().create(validated_data)