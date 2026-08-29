import pytest

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from apps.users.models import User
from apps.organizations.models import Organization, Membership
from apps.projects.models import Project
from apps.sprints.models import Sprint


@pytest.mark.django_db
class TestSprint:

    def setup_method(self):
        self.client = APIClient()

        self.owner = User.objects.create_user(
            email="owner@example.com",
            username="owner",
            password="TestPassword123!",
        )

        self.member = User.objects.create_user(
            email="member@example.com",
            username="member",
            password="TestPassword123!",
        )

        self.other_user = User.objects.create_user(
            email="other@example.com",
            username="other",
            password="TestPassword123!",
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

        self.project = Project.objects.create(
            name="Test Project",
            slug="test-project",
            description="Test project",
            organization=self.organization,
            owner=self.owner,
        )

    def test_member_can_list_sprints(self):
        Sprint.objects.create(
            project=self.project,
            name="Sprint 1",
            goal="First sprint",
        )

        self.client.force_authenticate(user=self.member)

        response = self.client.get(
            reverse("sprint-list-create")
        )

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1

    def test_member_can_create_sprint(self):
        self.client.force_authenticate(user=self.member)

        response = self.client.post(
            reverse("sprint-list-create"),
            {
                "project": str(self.project.id),
                "name": "Sprint 1",
                "goal": "First sprint",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED

        assert Sprint.objects.filter(
            project=self.project,
            name="Sprint 1",
        ).exists()

    def test_non_member_cannot_create_sprint(self):
        self.client.force_authenticate(user=self.other_user)

        response = self.client.post(
            reverse("sprint-list-create"),
            {
                "project": str(self.project.id),
                "name": "Sprint 1",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_member_can_retrieve_sprint(self):
        sprint = Sprint.objects.create(
            project=self.project,
            name="Sprint 1",
        )

        self.client.force_authenticate(user=self.member)

        response = self.client.get(
            reverse(
                "sprint-detail",
                kwargs={"pk": sprint.id},
            )
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.data["name"] == "Sprint 1"

    def test_member_can_update_sprint(self):
        sprint = Sprint.objects.create(
            project=self.project,
            name="Sprint 1",
        )

        self.client.force_authenticate(user=self.member)

        response = self.client.patch(
            reverse(
                "sprint-detail",
                kwargs={"pk": sprint.id},
            ),
            {
                "name": "Sprint Updated",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK

        sprint.refresh_from_db()

        assert sprint.name == "Sprint Updated"

    def test_member_can_delete_sprint(self):
        sprint = Sprint.objects.create(
            project=self.project,
            name="Sprint 1",
        )

        self.client.force_authenticate(user=self.member)

        response = self.client.delete(
            reverse(
                "sprint-detail",
                kwargs={"pk": sprint.id},
            )
        )

        assert response.status_code == status.HTTP_204_NO_CONTENT

        assert not Sprint.objects.filter(
            id=sprint.id
        ).exists()

    def test_invalid_sprint_dates(self):
        self.client.force_authenticate(user=self.member)

        response = self.client.post(
            reverse("sprint-list-create"),
            {
                "project": str(self.project.id),
                "name": "Sprint 1",
                "start_date": "2026-08-20T10:00:00Z",
                "end_date": "2026-08-19T10:00:00Z",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_duplicate_sprint_name_is_not_allowed(self):
        Sprint.objects.create(
            project=self.project,
            name="Sprint 1",
        )

        self.client.force_authenticate(user=self.member)

        response = self.client.post(
            reverse("sprint-list-create"),
            {
                "project": str(self.project.id),
                "name": "Sprint 1",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST