from django.urls import reverse

import pytest

from rest_framework import status
from rest_framework.test import APIClient

from apps.issue_types.models import IssueType
from apps.organizations.models import Membership, Organization
from apps.users.models import User


@pytest.mark.django_db
class TestIssueTypes:

    def setup_method(self):
        self.client = APIClient()

        self.owner = User.objects.create_user(
            username="owner",
            email="owner@example.com",
            password="password123",
        )

        self.member = User.objects.create_user(
            username="member",
            email="member@example.com",
            password="password123",
        )

        self.organization = Organization.objects.create(
            name="Test Organization",
            slug="test-organization",
            owner=self.owner,
        )

        Membership.objects.create(
            user=self.owner,
            organization=self.organization,
            role="admin",
        )

        Membership.objects.create(
            user=self.member,
            organization=self.organization,
            role="member",
        )

    def test_owner_can_create_issue_type(self):
        self.client.force_authenticate(
            user=self.owner
        )

        url = reverse("issue-type-list-create")

        response = self.client.post(
            url,
            {
                "organization": str(self.organization.id),
                "name": "Bug",
                "description": "Software bug",
                "type": "bug",
                "color": "#EF4444",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED
        assert IssueType.objects.filter(
            organization=self.organization,
            name="Bug",
        ).exists()

    def test_member_can_list_issue_types(self):
        IssueType.objects.create(
            organization=self.organization,
            name="Bug",
            type="bug",
        )

        self.client.force_authenticate(
            user=self.member
        )

        url = reverse("issue-type-list-create")

        response = self.client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert response.data["count"] == 1
        assert len(response.data["results"]) == 1

    def test_member_cannot_create_issue_type(self):
        self.client.force_authenticate(
            user=self.member
        )

        url = reverse("issue-type-list-create")

        response = self.client.post(
            url,
            {
                "organization": str(self.organization.id),
                "name": "Story",
                "type": "story",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN