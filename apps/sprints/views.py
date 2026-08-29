from rest_framework import generics
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated

from apps.sprints.models import Sprint
from apps.sprints.permissions import IsSprintProjectMember
from apps.sprints.serializers import SprintSerializer


class SprintListCreateView(generics.ListCreateAPIView):
    serializer_class = SprintSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None

    def get_queryset(self):
        queryset = (
            Sprint.objects
            .filter(
                project__organization__members=self.request.user,
            )
            .select_related(
                "project",
                "project__organization",
            )
            .distinct()
        )

        project = self.request.query_params.get("project")
        status_value = self.request.query_params.get("status")

        if project:
            queryset = queryset.filter(
                project_id=project,
            )

        if status_value:
            queryset = queryset.filter(
                status=status_value,
            )

        return queryset

    def perform_create(self, serializer):
        project = serializer.validated_data["project"]

        if not project.organization.members.filter(
            id=self.request.user.id,
        ).exists():
            raise PermissionDenied(
                "You are not a member of this organization."
            )

        serializer.save()


class SprintDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = SprintSerializer
    permission_classes = [
        IsAuthenticated,
        IsSprintProjectMember,
    ]

    def get_queryset(self):
        return (
            Sprint.objects
            .filter(
                project__organization__members=self.request.user,
            )
            .select_related(
                "project",
                "project__organization",
            )
            .distinct()
        )

    def perform_update(self, serializer):
        serializer.save()

    def perform_destroy(self, instance):
        instance.delete()