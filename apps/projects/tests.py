import uuid
from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from apps.labels.models import Label
from apps.organizations.models import Membership, Organization
from apps.projects.models import Comment, Project, Task
from apps.users.models import User


@pytest.mark.django_db
class TestProjects:

    @pytest.fixture(autouse=True)
    def setup(self):
        self.client = APIClient()

        unique_id = uuid.uuid4().hex[:10]

        self.owner = User.objects.create_user(
            username=f"owner_{unique_id}",
            email=f"owner_{unique_id}@example.com",
            password="testpass123",
        )

        self.member = User.objects.create_user(
            username=f"member_{unique_id}",
            email=f"member_{unique_id}@example.com",
            password="testpass123",
        )

        self.outsider = User.objects.create_user(
            username=f"outsider_{unique_id}",
            email=f"outsider_{unique_id}@example.com",
            password="testpass123",
        )

        self.organization = Organization.objects.create(
            name=f"Test Organization {unique_id}",
            slug=f"test-organization-{unique_id}",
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
            name=f"Test Project {unique_id}",
            slug=f"test-project-{unique_id}",
            description="Test project description",
            organization=self.organization,
            owner=self.owner,
        )

    # =========================================================
    # PROJECT
    # =========================================================

    def test_member_can_list_projects(self):
        self.client.force_authenticate(user=self.member)

        response = self.client.get(
            reverse("project-list-create")
        )

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]["name"] == self.project.name

    def test_outsider_cannot_see_projects(self):
        self.client.force_authenticate(user=self.outsider)

        response = self.client.get(
            reverse("project-list-create")
        )

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 0

    def test_member_can_create_project(self):
        self.client.force_authenticate(user=self.member)

        unique_id = uuid.uuid4().hex[:10]

        response = self.client.post(
            reverse("project-list-create"),
            {
                "name": f"New Project {unique_id}",
                "slug": f"new-project-{unique_id}",
                "description": "New project description",
                "organization": str(self.organization.id),
            },
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED

        project = Project.objects.get(
            slug=f"new-project-{unique_id}"
        )

        assert project.owner == self.member
        assert project.organization == self.organization

    def test_project_owner_can_update_project(self):
        self.client.force_authenticate(user=self.owner)

        response = self.client.patch(
            reverse(
                "project-detail",
                kwargs={"slug": self.project.slug},
            ),
            {
                "name": "Updated Project",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK

        self.project.refresh_from_db()

        assert self.project.name == "Updated Project"

    def test_member_cannot_update_project(self):
        self.client.force_authenticate(user=self.member)

        response = self.client.patch(
            reverse(
                "project-detail",
                kwargs={"slug": self.project.slug},
            ),
            {
                "name": "Hacked Project",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN

        self.project.refresh_from_db()

        assert self.project.name != "Hacked Project"

    def test_project_owner_can_delete_project(self):
        self.client.force_authenticate(user=self.owner)

        project_id = self.project.id

        response = self.client.delete(
            reverse(
                "project-detail",
                kwargs={"slug": self.project.slug},
            )
        )

        assert response.status_code == status.HTTP_204_NO_CONTENT

        assert not Project.objects.filter(
            id=project_id
        ).exists()

    # =========================================================
    # TASK
    # =========================================================

    def test_member_can_create_task(self):
        self.client.force_authenticate(user=self.member)

        response = self.client.post(
            reverse("task-list-create"),
            {
                "title": "Fix login bug",
                "description": "Fix authentication problem",
                "project": str(self.project.id),
                "priority": 3,
                "estimated_hours": "4.00",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED

        task = Task.objects.get(
            title="Fix login bug"
        )

        assert task.project == self.project
        assert task.reporter == self.member

    def test_member_can_list_tasks(self):
        Task.objects.create(
            title="Task 1",
            project=self.project,
            reporter=self.member,
            estimated_hours=2,
        )

        Task.objects.create(
            title="Task 2",
            project=self.project,
            reporter=self.member,
            estimated_hours=3,
        )

        self.client.force_authenticate(user=self.member)

        response = self.client.get(
            reverse("task-list-create")
        )

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2

    def test_outsider_cannot_see_tasks(self):
        Task.objects.create(
            title="Private Task",
            project=self.project,
            reporter=self.member,
            estimated_hours=2,
        )

        self.client.force_authenticate(user=self.outsider)

        response = self.client.get(
            reverse("task-list-create")
        )

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 0

    def test_member_can_update_task(self):
        task = Task.objects.create(
            title="Old Task",
            project=self.project,
            reporter=self.member,
            estimated_hours=2,
        )

        self.client.force_authenticate(user=self.member)

        response = self.client.patch(
            reverse(
                "task-detail",
                kwargs={"pk": task.id},
            ),
            {
                "title": "Updated Task",
                "is_done": True,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK

        task.refresh_from_db()

        assert task.title == "Updated Task"
        assert task.is_done is True

    def test_member_can_delete_task(self):
        task = Task.objects.create(
            title="Delete Me",
            project=self.project,
            reporter=self.member,
            estimated_hours=1,
        )

        task_id = task.id

        self.client.force_authenticate(user=self.member)

        response = self.client.delete(
            reverse(
                "task-detail",
                kwargs={"pk": task.id},
            )
        )

        assert response.status_code == status.HTTP_204_NO_CONTENT

        assert not Task.objects.filter(
            id=task_id
        ).exists()

    # =========================================================
    # LABEL ↔ TASK
    # =========================================================

    def test_member_can_assign_organization_label_to_task(self):
        label = Label.objects.create(
            name="Backend",
            color="#6366F1",
            organization=self.organization,
        )

        self.client.force_authenticate(user=self.member)

        response = self.client.post(
            reverse("task-list-create"),
            {
                "title": "Backend Task",
                "project": str(self.project.id),
                "estimated_hours": "3.00",
                "labels": [str(label.id)],
            },
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED

        task = Task.objects.get(
            title="Backend Task"
        )

        assert task.labels.filter(
            id=label.id
        ).exists()

    # =========================================================
    # COMMENTS
    # =========================================================

    def test_member_can_create_comment(self):
        task = Task.objects.create(
            title="Comment Task",
            project=self.project,
            reporter=self.member,
            estimated_hours=2,
        )

        self.client.force_authenticate(user=self.member)

        response = self.client.post(
            reverse(
                "comment-list-create",
                kwargs={"task_id": task.id},
            ),
            {
                "body": "This is a test comment",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED

        comment = Comment.objects.get(
            task=task
        )

        assert comment.author == self.member
        assert comment.body == "This is a test comment"

    def test_member_can_list_task_comments(self):
        task = Task.objects.create(
            title="Comment Task",
            project=self.project,
            reporter=self.member,
            estimated_hours=2,
        )

        Comment.objects.create(
            task=task,
            author=self.member,
            body="Comment 1",
        )

        Comment.objects.create(
            task=task,
            author=self.owner,
            body="Comment 2",
        )

        self.client.force_authenticate(user=self.member)

        response = self.client.get(
            reverse(
                "comment-list-create",
                kwargs={"task_id": task.id},
            )
        )

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2

    def test_comment_author_can_delete_comment(self):
        task = Task.objects.create(
            title="Comment Task",
            project=self.project,
            reporter=self.member,
            estimated_hours=2,
        )

        comment = Comment.objects.create(
            task=task,
            author=self.member,
            body="Delete this comment",
        )

        comment_id = comment.id

        self.client.force_authenticate(user=self.member)

        response = self.client.delete(
            reverse(
                "comment-detail",
                kwargs={"pk": comment.id},
            )
        )

        assert response.status_code == status.HTTP_204_NO_CONTENT

        assert not Comment.objects.filter(
            id=comment_id
        ).exists()

    def test_other_user_cannot_delete_comment(self):
        task = Task.objects.create(
            title="Comment Task",
            project=self.project,
            reporter=self.member,
            estimated_hours=2,
        )

        comment = Comment.objects.create(
            task=task,
            author=self.member,
            body="Protected comment",
        )

        self.client.force_authenticate(user=self.owner)

        response = self.client.delete(
            reverse(
                "comment-detail",
                kwargs={"pk": comment.id},
            )
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN

        assert Comment.objects.filter(
            id=comment.id
        ).exists()

    # =========================================================
    # PROJECT STATS
    # =========================================================

    def test_project_stats(self):
        Task.objects.create(
            title="Completed Task",
            project=self.project,
            reporter=self.member,
            estimated_hours=2,
            is_done=True,
        )

        Task.objects.create(
            title="Pending Task",
            project=self.project,
            reporter=self.member,
            estimated_hours=3,
        )

        Task.objects.create(
            title="Overdue Task",
            project=self.project,
            reporter=self.member,
            estimated_hours=1,
            due_date=timezone.now() - timedelta(days=1),
        )

        self.client.force_authenticate(user=self.member)

        response = self.client.get(
            reverse(
                "project-stats",
                kwargs={"slug": self.project.slug},
            )
        )

        assert response.status_code == status.HTTP_200_OK

        assert response.data["total_tasks"] == 3
        assert response.data["completed_tasks"] == 1
        assert response.data["overdue_tasks"] == 1
        assert response.data["completed_percentage"] == 33.33
        assert response.data["members_count"] == 0