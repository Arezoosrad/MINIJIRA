from django.test import TestCase

# Create your tests here.
from django.contrib.contenttypes.models import ContentType
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.users.models import User
from apps.notifications.tasks import create_notification_task

from .models import Notification, NotificationType


class NotificationModelTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="arezoo",
            email="arezoo@example.com",
            password="StrongPassword123!",
        )

    def test_create_notification(self):
        notification = Notification.objects.create(
            recipient=self.user,
            notification_type=NotificationType.SYSTEM,
            title="System Notification",
            message="This is a test notification.",
        )

        self.assertEqual(notification.recipient, self.user)
        self.assertEqual(
            notification.notification_type,
            NotificationType.SYSTEM,
        )
        self.assertFalse(notification.is_read)
        self.assertIsNone(notification.read_at)

    def test_notification_string(self):
        notification = Notification.objects.create(
            recipient=self.user,
            notification_type=NotificationType.SYSTEM,
            title="System Notification",
            message="Test message",
        )

        self.assertIn(
            self.user.username,
            str(notification),
        )

        self.assertIn(
            "System Notification",
            str(notification),
        )

    def test_mark_notification_as_read(self):
        notification = Notification.objects.create(
            recipient=self.user,
            notification_type=NotificationType.SYSTEM,
            title="System Notification",
            message="Test message",
        )

        notification.is_read = True
        notification.read_at = timezone.now()
        notification.save()

        notification.refresh_from_db()

        self.assertTrue(notification.is_read)
        self.assertIsNotNone(notification.read_at)


class NotificationAPITests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="arezoo",
            email="arezoo@example.com",
            password="StrongPassword123!",
        )

        self.other_user = User.objects.create_user(
            username="other",
            email="other@example.com",
            password="StrongPassword123!",
        )

        self.client.force_authenticate(
            user=self.user
        )

        self.notification = Notification.objects.create(
            recipient=self.user,
            notification_type=NotificationType.SYSTEM,
            title="System Notification",
            message="Test notification",
        )

        self.other_notification = Notification.objects.create(
            recipient=self.other_user,
            notification_type=NotificationType.SYSTEM,
            title="Private Notification",
            message="Other user's notification",
        )

    def test_list_only_my_notifications(self):
        response = self.client.get(
            "/api/notifications/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            len(response.data["results"]),
            1,
        )

    def test_retrieve_my_notification(self):
        response = self.client.get(
            f"/api/notifications/{self.notification.pk}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            response.data["id"],
            str(self.notification.pk),
        )

    def test_cannot_retrieve_other_user_notification(self):
        response = self.client.get(
            f"/api/notifications/{self.other_notification.pk}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_cannot_create_notification_through_api(self):
        response = self.client.post(
            "/api/notifications/",
            {
                "title": "Fake Notification",
                "message": "Should not be created",
                "notification_type": NotificationType.SYSTEM,
            },
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )

    def test_cannot_delete_notification_through_api(self):
        response = self.client.delete(
            f"/api/notifications/{self.notification.pk}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )

    def test_mark_notification_as_read(self):
        response = self.client.post(
            f"/api/notifications/"
            f"{self.notification.pk}/mark-read/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.notification.refresh_from_db()

        self.assertTrue(
            self.notification.is_read
        )

        self.assertIsNotNone(
            self.notification.read_at
        )

    def test_mark_notification_as_unread(self):
        self.notification.is_read = True
        self.notification.read_at = timezone.now()
        self.notification.save()

        response = self.client.post(
            f"/api/notifications/"
            f"{self.notification.pk}/mark-unread/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.notification.refresh_from_db()

        self.assertFalse(
            self.notification.is_read
        )

        self.assertIsNone(
            self.notification.read_at
        )

    def test_mark_all_notifications_as_read(self):
        Notification.objects.create(
            recipient=self.user,
            notification_type=NotificationType.TASK_UPDATED,
            title="Task Updated",
            message="Task was updated.",
        )

        response = self.client.post(
            "/api/notifications/mark-all-read/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        unread_count = Notification.objects.filter(
            recipient=self.user,
            is_read=False,
        ).count()

        self.assertEqual(
            unread_count,
            0,
        )

    def test_filter_unread_notifications(self):
        response = self.client.get(
            "/api/notifications/?is_read=false"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        for item in response.data["results"]:
            self.assertFalse(
                item["is_read"]
            )

    def test_search_notifications(self):
        response = self.client.get(
            "/api/notifications/?search=System"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertGreaterEqual(
            len(response.data["results"]),
            1,
        )

class NotificationCeleryTaskTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="celery_user",
            email="celery@example.com",
            password="StrongPassword123!",
        )

    def test_create_notification_task(self):
        result = create_notification_task.run(
            recipient_id=self.user.id,
            notification_type=NotificationType.SYSTEM,
            title="Celery Notification",
            message="Created asynchronously.",
        )

        notification = Notification.objects.get(
            id=result["notification_id"]
        )

        self.assertEqual(
            notification.recipient,
            self.user,
        )
        self.assertEqual(
            notification.notification_type,
            NotificationType.SYSTEM,
        )
        self.assertEqual(
            notification.title,
            "Celery Notification",
        )
