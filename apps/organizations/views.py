from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from apps.organizations.models import (
    Organization,
    Membership,
)
from apps.organizations.permissions import (
    IsOrganizationMember,
    IsOrganizationOwner,
)
from apps.organizations.serializers import (
    MembershipCreateSerializer,
    MembershipSerializer,
    OrganizationDetailSerializer,
    OrganizationSerializer,
)


class OrganizationListCreateView(
    generics.ListCreateAPIView
):
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Organization.objects.filter(
            members=self.request.user
        ).select_related(
            "owner"
        ).prefetch_related(
            "members"
        ).distinct()

    def get_serializer_class(self):
        return OrganizationSerializer


class OrganizationDetailView(
    generics.RetrieveUpdateDestroyAPIView
):
    permission_classes = [
        IsAuthenticated,
        IsOrganizationMember,
    ]

    lookup_field = "slug"

    def get_queryset(self):
        return Organization.objects.select_related(
            "owner"
        ).prefetch_related(
            "memberships__user",
            "projects",
        )

    def get_serializer_class(self):
        if self.request.method in [
            "PUT",
            "PATCH",
        ]:
            return OrganizationSerializer

        return OrganizationDetailSerializer


class MembershipListCreateView(
    generics.ListCreateAPIView
):
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Membership.objects.filter(
            organization__members=self.request.user
        ).select_related(
            "user",
            "organization",
        )

    def get_serializer_class(self):
        if self.request.method == "POST":
            return MembershipCreateSerializer

        return MembershipSerializer


class MembershipDetailView(
    generics.RetrieveUpdateDestroyAPIView
):
    permission_classes = [IsAuthenticated]

    queryset = Membership.objects.select_related(
        "user",
        "organization",
    )

    def get_serializer_class(self):
        if self.request.method in [
            "PUT",
            "PATCH",
        ]:
            return MembershipCreateSerializer

        return MembershipSerializer