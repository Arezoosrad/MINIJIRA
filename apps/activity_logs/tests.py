from django.contrib.contenttypes.models import ContentType

from rest_framework import status
from rest_framework.test import APITestCase

from apps.organizations.models import Organization
from apps.projects.models import Project
from apps.users.models import User

from .models import ActivityAction, ActivityLog


class ActivityLogModelTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="arezoo",
            email="arezoo@example.com",
            password="StrongPassword123!",
        )

        self.organization = Organization.objects.create(
            name="Test Organization",
            slug="test-organization",
            owner=self.user,
        )

        self.project = Project.objects.create(
            name="Test Project",
            slug="test-project",
            description="Test project",
            organization=self.organization,
            owner=self.user,
        )

    def test_create_activity_log(self):
        content_type = ContentType.objects.get_for_model(Project)

        log = ActivityLog.objects.create(
            actor=self.user,
            action=ActivityAction.CREATED,
            content_type=content_type,
            object_id=str(self.project.pk),
            description="Project created",
        )

        self.assertEqual(log.actor, self.user)
        self.assertEqual(log.action, ActivityAction.CREATED)
        self.assertEqual(log.target, self.project)

    def test_activity_log_string(self):
        content_type = ContentType.objects.get_for_model(Project)

        log = ActivityLog.objects.create(
            actor=self.user,
            action=ActivityAction.CREATED,
            content_type=content_type,
            object_id=str(self.project.pk),
        )

        self.assertIn("Created", str(log))


class ActivityLogAPITests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="arezoo",
            email="arezoo@example.com",
            password="StrongPassword123!",
        )

        self.client.force_authenticate(user=self.user)

        self.organization = Organization.objects.create(
            name="Test Organization",
            slug="test-organization",
            owner=self.user,
        )

        self.project = Project.objects.create(
            name="Test Project",
            slug="test-project",
            description="Test project",
            organization=self.organization,
            owner=self.user,
        )

        content_type = ContentType.objects.get_for_model(Project)

        self.log = ActivityLog.objects.create(
            actor=self.user,
            action=ActivityAction.CREATED,
            content_type=content_type,
            object_id=str(self.project.pk),
            description="Project created",
        )

    def test_list_activity_logs(self):
        response = self.client.get("/api/activity-logs/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

    def test_retrieve_activity_log(self):
        response = self.client.get(
            f"/api/activity-logs/{self.log.pk}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

    def test_cannot_create_activity_log_through_api(self):
        content_type = ContentType.objects.get_for_model(Project)

        response = self.client.post(
            "/api/activity-logs/",
            {
                "action": ActivityAction.CREATED,
                "content_type": content_type.pk,
                "object_id": str(self.project.pk),
            },
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )

    def test_cannot_delete_activity_log_through_api(self):
        response = self.client.delete(
            f"/api/activity-logs/{self.log.pk}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )