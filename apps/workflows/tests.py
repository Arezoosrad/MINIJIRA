import pytest

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from apps.workflows.models import Workflow, WorkflowStatus
from apps.organizations.models import Organization, Membership
from apps.projects.models import Project
from apps.users.models import User


@pytest.mark.django_db
class TestWorkflows:

    def setup_method(self):
        self.client = APIClient()

        self.owner = User.objects.create_user(
            username="owner",
            email="owner@test.com",
            password="Test1234!",
        )

        self.member = User.objects.create_user(
            username="member",
            email="member@test.com",
            password="Test1234!",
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
            organization=self.organization,
            owner=self.owner,
        )

    def test_member_can_list_workflows(self):
        Workflow.objects.create(
            project=self.project,
            name="Default Workflow",
        )

        self.client.force_authenticate(user=self.member)

        response = self.client.get(
            reverse("workflow-list-create")
        )

        assert response.status_code == status.HTTP_200_OK

        data = response.data.get(
            "results",
            response.data,
        )

        assert len(data) == 1
        assert data[0]["name"] == "Default Workflow"

    def test_member_can_create_workflow(self):
        self.client.force_authenticate(user=self.member)

        response = self.client.post(
            reverse("workflow-list-create"),
            {
                "project": str(self.project.id),
                "name": "Development Workflow",
                "description": "Development workflow",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED

        assert Workflow.objects.filter(
            name="Development Workflow"
        ).exists()

    def test_non_member_cannot_create_workflow(self):
        outsider = User.objects.create_user(
            username="outsider",
            email="outsider@test.com",
            password="Test1234!",
        )

        self.client.force_authenticate(user=outsider)

        response = self.client.post(
            reverse("workflow-list-create"),
            {
                "project": str(self.project.id),
                "name": "Unauthorized Workflow",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_member_can_retrieve_workflow(self):
        workflow = Workflow.objects.create(
            project=self.project,
            name="Default Workflow",
        )

        self.client.force_authenticate(user=self.member)

        response = self.client.get(
            reverse(
                "workflow-detail",
                kwargs={"pk": workflow.id},
            )
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.data["name"] == "Default Workflow"

    def test_member_can_update_workflow(self):
        workflow = Workflow.objects.create(
            project=self.project,
            name="Old Workflow",
        )

        self.client.force_authenticate(user=self.member)

        response = self.client.patch(
            reverse(
                "workflow-detail",
                kwargs={"pk": workflow.id},
            ),
            {
                "name": "Updated Workflow",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK

        workflow.refresh_from_db()

        assert workflow.name == "Updated Workflow"

    def test_member_can_delete_workflow(self):
        workflow = Workflow.objects.create(
            project=self.project,
            name="Delete Me",
        )

        self.client.force_authenticate(user=self.member)

        response = self.client.delete(
            reverse(
                "workflow-detail",
                kwargs={"pk": workflow.id},
            )
        )

        assert response.status_code == status.HTTP_204_NO_CONTENT

        assert not Workflow.objects.filter(
            id=workflow.id
        ).exists()

    def test_workflow_status_can_be_created(self):
        workflow = Workflow.objects.create(
            project=self.project,
            name="Default Workflow",
        )

        status_obj = WorkflowStatus.objects.create(
            workflow=workflow,
            name="To Do",
            key="todo",
            position=1,
        )

        assert status_obj.workflow == workflow
        assert status_obj.name == "To Do"
        assert status_obj.position == 1

    def test_workflow_statuses_are_ordered(self):
        workflow = Workflow.objects.create(
            project=self.project,
            name="Default Workflow",
        )

        WorkflowStatus.objects.create(
            workflow=workflow,
            name="Done",
            key="done",
            position=3,
        )

        WorkflowStatus.objects.create(
            workflow=workflow,
            name="In Progress",
            key="in-progress",
            position=2,
        )

        WorkflowStatus.objects.create(
            workflow=workflow,
            name="To Do",
            key="todo",
            position=1,
        )

        statuses = WorkflowStatus.objects.filter(
            workflow=workflow
        ).order_by("position")

        assert list(
            statuses.values_list("name", flat=True)
        ) == [
            "To Do",
            "In Progress",
            "Done",
        ]
