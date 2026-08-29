import pytest

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from apps.users.models import User
from apps.organizations.models import Organization, Membership
from apps.projects.models import Project
from apps.boards.models import Board, BoardColumn


@pytest.mark.django_db
class TestBoards:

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

        self.outsider = User.objects.create_user(
            email="outsider@example.com",
            username="outsider",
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

        self.project.members.add(self.member)

    def test_member_can_list_boards(self):
        Board.objects.create(
            project=self.project,
            name="Main Board",
            description="Test board",
        )

        self.client.force_authenticate(user=self.member)

        response = self.client.get(
            reverse("board-list-create")
        )
        assert response.status_code == status.HTTP_200_OK
        assert response.data["count"] == 1
        assert len(response.data["results"]) == 1
        assert response.data["results"][0]["name"] == "Main Board"

    def test_member_can_create_board(self):
        self.client.force_authenticate(user=self.member)

        response = self.client.post(
            reverse("board-list-create"),
            {
                "project": str(self.project.id),
                "name": "Main Board",
                "description": "Project board",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED

        assert Board.objects.filter(
            project=self.project,
            name="Main Board",
        ).exists()

    def test_outsider_cannot_create_board(self):
        self.client.force_authenticate(user=self.outsider)

        response = self.client.post(
            reverse("board-list-create"),
            {
                "project": str(self.project.id),
                "name": "Unauthorized Board",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_member_can_retrieve_board(self):
        board = Board.objects.create(
            project=self.project,
            name="Main Board",
        )

        self.client.force_authenticate(user=self.member)

        response = self.client.get(
            reverse(
                "board-detail",
                kwargs={"pk": board.id},
            )
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.data["name"] == "Main Board"

    def test_member_can_update_board(self):
        board = Board.objects.create(
            project=self.project,
            name="Main Board",
        )

        self.client.force_authenticate(user=self.member)

        response = self.client.patch(
            reverse(
                "board-detail",
                kwargs={"pk": board.id},
            ),
            {
                "name": "Updated Board",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK

        board.refresh_from_db()

        assert board.name == "Updated Board"

    def test_member_can_delete_board(self):
        board = Board.objects.create(
            project=self.project,
            name="Main Board",
        )

        self.client.force_authenticate(user=self.member)

        response = self.client.delete(
            reverse(
                "board-detail",
                kwargs={"pk": board.id},
            )
        )

        assert response.status_code == status.HTTP_204_NO_CONTENT

        assert not Board.objects.filter(
            id=board.id
        ).exists()

    def test_member_can_create_column(self):
        board = Board.objects.create(
            project=self.project,
            name="Main Board",
        )

        self.client.force_authenticate(user=self.member)

        response = self.client.post(
            reverse("board-column-list-create"),
            {
                "board": str(board.id),
                "name": "To Do",
                "position": 1,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED

        assert BoardColumn.objects.filter(
            board=board,
            name="To Do",
        ).exists()

    def test_member_can_list_columns(self):
        board = Board.objects.create(
            project=self.project,
            name="Main Board",
        )

        BoardColumn.objects.create(
            board=board,
            name="To Do",
            position=1,
        )

        BoardColumn.objects.create(
            board=board,
            name="Done",
            position=2,
        )

        self.client.force_authenticate(user=self.member)

        response = self.client.get(
            reverse("board-column-list-create")
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.data["count"] == 2
        assert len(response.data["results"]) == 2

    def test_member_can_update_column(self):
        board = Board.objects.create(
            project=self.project,
            name="Main Board",
        )

        column = BoardColumn.objects.create(
            board=board,
            name="To Do",
            position=1,
        )

        self.client.force_authenticate(user=self.member)

        response = self.client.patch(
            reverse(
                "board-column-detail",
                kwargs={"pk": column.id},
            ),
            {
                "name": "In Progress",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK

        column.refresh_from_db()

        assert column.name == "In Progress"

    def test_member_can_delete_column(self):
        board = Board.objects.create(
            project=self.project,
            name="Main Board",
        )

        column = BoardColumn.objects.create(
            board=board,
            name="To Do",
            position=1,
        )

        self.client.force_authenticate(user=self.member)

        response = self.client.delete(
            reverse(
                "board-column-detail",
                kwargs={"pk": column.id},
            )
        )

        assert response.status_code == status.HTTP_204_NO_CONTENT

        assert not BoardColumn.objects.filter(
            id=column.id
        ).exists()

    def test_duplicate_column_name_is_not_allowed(self):
        board = Board.objects.create(
            project=self.project,
            name="Main Board",
        )

        BoardColumn.objects.create(
            board=board,
            name="To Do",
            position=1,
        )

        self.client.force_authenticate(user=self.member)

        response = self.client.post(
            reverse("board-column-list-create"),
            {
                "board": str(board.id),
                "name": "To Do",
                "position": 2,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST