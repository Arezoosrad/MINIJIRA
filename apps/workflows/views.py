from rest_framework import generics
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated

from apps.workflows.models import (
    Workflow,
    WorkflowStatus,
    WorkflowTransition,
)
from apps.workflows.permissions import IsProjectMember
from apps.workflows.serializers import (
    WorkflowSerializer,
    WorkflowStatusSerializer,
    WorkflowTransitionSerializer,
)


class WorkflowListCreateView(
    generics.ListCreateAPIView
):
    permission_classes = [IsAuthenticated]
    serializer_class = WorkflowSerializer

    def get_queryset(self):
        return Workflow.objects.filter(
            project__organization__members=self.request.user
        ).select_related(
            "project",
        ).prefetch_related(
            "statuses",
            "transitions",
        ).distinct()

    def perform_create(self, serializer):
        project = serializer.validated_data["project"]

        if not project.organization.members.filter(
            id=self.request.user.id
        ).exists():
            raise PermissionDenied(
                "شما عضو سازمان این پروژه نیستید."
            )

        serializer.save()


class WorkflowDetailView(
    generics.RetrieveUpdateDestroyAPIView
):
    permission_classes = [
        IsAuthenticated,
        IsProjectMember,
    ]
    serializer_class = WorkflowSerializer

    def get_queryset(self):
        return Workflow.objects.filter(
            project__organization__members=self.request.user
        ).select_related(
            "project",
        ).prefetch_related(
            "statuses",
            "transitions",
        ).distinct()


class WorkflowStatusListCreateView(
    generics.ListCreateAPIView
):
    permission_classes = [IsAuthenticated]
    serializer_class = WorkflowStatusSerializer

    def get_queryset(self):
        return WorkflowStatus.objects.filter(
            workflow__project__organization__members=self.request.user
        ).select_related(
            "workflow",
        ).distinct()

    def perform_create(self, serializer):
        workflow = serializer.validated_data["workflow"]

        if not workflow.project.organization.members.filter(
            id=self.request.user.id
        ).exists():
            raise PermissionDenied(
                "شما عضو سازمان این پروژه نیستید."
            )

        serializer.save()


class WorkflowStatusDetailView(
    generics.RetrieveUpdateDestroyAPIView
):
    permission_classes = [IsAuthenticated]
    serializer_class = WorkflowStatusSerializer

    def get_queryset(self):
        return WorkflowStatus.objects.filter(
            workflow__project__organization__members=self.request.user
        ).select_related(
            "workflow",
        ).distinct()


class WorkflowTransitionListCreateView(
    generics.ListCreateAPIView
):
    permission_classes = [IsAuthenticated]
    serializer_class = WorkflowTransitionSerializer

    def get_queryset(self):
        return WorkflowTransition.objects.filter(
            workflow__project__organization__members=self.request.user
        ).select_related(
            "workflow",
            "from_status",
            "to_status",
        ).distinct()

    def perform_create(self, serializer):
        workflow = serializer.validated_data["workflow"]

        if not workflow.project.organization.members.filter(
            id=self.request.user.id
        ).exists():
            raise PermissionDenied(
                "شما عضو سازمان این پروژه نیستید."
            )

        serializer.save()


class WorkflowTransitionDetailView(
    generics.RetrieveUpdateDestroyAPIView
):
    permission_classes = [IsAuthenticated]
    serializer_class = WorkflowTransitionSerializer

    def get_queryset(self):
        return WorkflowTransition.objects.filter(
            workflow__project__organization__members=self.request.user
        ).select_related(
            "workflow",
            "from_status",
            "to_status",
        ).distinct()