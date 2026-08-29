from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from apps.issue_types.models import IssueType
from apps.issue_types.permissions import (
    IsIssueTypeOrganizationMember,
    IsIssueTypeOrganizationOwner,
)
from apps.issue_types.serializers import IssueTypeSerializer


class IssueTypeListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = IssueTypeSerializer

    def get_queryset(self):
        return (
            IssueType.objects
            .filter(
                organization__members=self.request.user,
            )
            .select_related(
                "organization",
            )
            .distinct()
        )

    def perform_create(self, serializer):
        organization = serializer.validated_data["organization"]

        if organization.owner != self.request.user:
            from rest_framework.exceptions import PermissionDenied

            raise PermissionDenied(
                "Only the organization owner can create issue types."
            )

        serializer.save()


class IssueTypeDetailView(
    generics.RetrieveUpdateDestroyAPIView
):
    serializer_class = IssueTypeSerializer
    permission_classes = [
        IsAuthenticated,
        IsIssueTypeOrganizationMember,
    ]

    def get_queryset(self):
        return (
            IssueType.objects
            .filter(
                organization__members=self.request.user,
            )
            .select_related(
                "organization",
            )
            .distinct()
        )

    def perform_update(self, serializer):
        if serializer.instance.organization.owner != self.request.user:
            from rest_framework.exceptions import PermissionDenied

            raise PermissionDenied(
                "Only the organization owner can update issue types."
            )

        serializer.save()

    def perform_destroy(self, instance):
        if instance.organization.owner != self.request.user:
            from rest_framework.exceptions import PermissionDenied

            raise PermissionDenied(
                "Only the organization owner can delete issue types."
            )

        instance.delete()