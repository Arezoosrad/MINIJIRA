
import uuid
from datetime import timedelta
import pytest
from apps.notifications.tasks import (
    create_notification_task,
    mark_old_notifications_read,
    delete_old_read_notifications,
)

from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from apps.attachments.models import Attachment
from apps.organizations.models import Membership, Organization
from apps.projects.models import Project, Task
from apps.users.models import User


@pytest.mark.django_db
class TestAttachments:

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
            organization=self.organization,
            owner=self.owner,
        )

        self.task = Task.objects.create(
            title="Test Task",
            project=self.project,
            reporter=self.member,
            estimated_hours=2,
        )

    @staticmethod
    def create_file(
        name="test.txt",
        content=b"Hello MINIJIRA",
        content_type="text/plain",
    ):
        return SimpleUploadedFile(
            name=name,
            content=content,
            content_type=content_type,
        )

    def attachment_url(self, attachment):
        return reverse(
            "attachment-detail",
            kwargs={"pk": attachment.id},
        )

    def task_attachments_url(self):
        return reverse(
            "attachment-list-create",
            kwargs={"task_id": self.task.id},
        )

    def test_member_can_upload_attachment(self):
        self.client.force_authenticate(user=self.member)

        response = self.client.post(
            self.task_attachments_url(),
            {
                "file": self.create_file(),
            },
            format="multipart",
        )

        assert response.status_code == status.HTTP_201_CREATED

        attachment = Attachment.objects.get(task=self.task)

        assert attachment.uploaded_by == self.member
        assert attachment.filename == "test.txt"
        assert attachment.file_size == len(b"Hello MINIJIRA")
        assert attachment.content_type == "text/plain"

    def test_member_can_list_task_attachments(self):
        content = b"Hello MINIJIRA"

        attachment = Attachment.objects.create(
            task=self.task,
            uploaded_by=self.member,
            file=self.create_file(content=content),
            filename="test.txt",
            file_size=len(content),
            content_type="text/plain",
        )

        self.client.force_authenticate(user=self.member)

        response = self.client.get(
            self.task_attachments_url()
        )

        assert response.status_code == status.HTTP_200_OK

        assert len(response.data) == 1
        assert response.data[0]["id"] == str(attachment.id)

    def test_member_can_retrieve_attachment(self):
        attachment = Attachment.objects.create(
            task=self.task,
            uploaded_by=self.member,
            file=self.create_file(),
            filename="test.txt",
            file_size=len(b"Hello MINIJIRA"),
            content_type="text/plain",
        )

        self.client.force_authenticate(user=self.member)

        response = self.client.get(
            self.attachment_url(attachment)
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.data["id"] == str(attachment.id)
        assert response.data["filename"] == "test.txt"

    def test_outsider_cannot_access_task_attachments(self):
        self.client.force_authenticate(user=self.outsider)

        response = self.client.get(
            self.task_attachments_url()
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_outsider_cannot_upload_attachment(self):
        self.client.force_authenticate(user=self.outsider)

        response = self.client.post(
            self.task_attachments_url(),
            {
                "file": self.create_file(),
            },
            format="multipart",
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_uploader_can_delete_attachment(self):
        attachment = Attachment.objects.create(
            task=self.task,
            uploaded_by=self.member,
            file=self.create_file(),
            filename="test.txt",
            file_size=len(b"Hello MINIJIRA"),
            content_type="text/plain",
        )

        attachment_id = attachment.id

        self.client.force_authenticate(user=self.member)

        response = self.client.delete(
            self.attachment_url(attachment)
        )

        assert response.status_code == status.HTTP_204_NO_CONTENT

        assert not Attachment.objects.filter(
            id=attachment_id
        ).exists()

    def test_other_member_cannot_delete_attachment(self):
        attachment = Attachment.objects.create(
            task=self.task,
            uploaded_by=self.owner,
            file=self.create_file(),
            filename="test.txt",
            file_size=len(b"Hello MINIJIRA"),
            content_type="text/plain",
        )

        self.client.force_authenticate(user=self.member)

        response = self.client.delete(
            self.attachment_url(attachment)
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN

        assert Attachment.objects.filter(
            id=attachment.id
        ).exists()

    def test_attachment_rejects_large_file(self):
        self.client.force_authenticate(user=self.member)

        large_content = b"x" * (10 * 1024 * 1024 + 1)

        response = self.client.post(
            self.task_attachments_url(),
            {
                "file": self.create_file(
                    content=large_content,
                ),
            },
            format="multipart",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_attachment_rejects_invalid_extension(self):
        self.client.force_authenticate(user=self.member)

        response = self.client.post(
            self.task_attachments_url(),
            {
                "file": self.create_file(
                    name="malware.exe",
                ),
            },
            format="multipart",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_unauthenticated_user_cannot_list_attachments(self):
        response = self.client.get(
            self.task_attachments_url()
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_attachment_is_deleted_with_task(self):
        attachment = Attachment.objects.create(
            task=self.task,
            uploaded_by=self.member,
            file=self.create_file(),
            filename="test.txt",
            file_size=len(b"Hello MINIJIRA"),
            content_type="text/plain",
        )

        attachment_id = attachment.id

        self.task.delete()

        assert not Attachment.objects.filter(
            id=attachment_id
        ).exists()
