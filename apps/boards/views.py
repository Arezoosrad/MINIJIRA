from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from apps.boards.models import Board, BoardColumn
from apps.boards.permissions import IsProjectMember
from apps.boards.serializers import (
    BoardColumnSerializer,
    BoardSerializer,
)


class BoardListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = BoardSerializer

    def get_queryset(self):
        return Board.objects.filter(
            project__organization__members=self.request.user
        ).select_related(
            "project",
        ).prefetch_related(
            "columns",
        ).distinct()

    def perform_create(self, serializer):
        project = serializer.validated_data["project"]

        if not project.organization.members.filter(
            id=self.request.user.id
        ).exists():
            from rest_framework.exceptions import PermissionDenied

            raise PermissionDenied(
                "شما عضو سازمان این پروژه نیستید."
            )

        serializer.save()


class BoardDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [
        IsAuthenticated,
        IsProjectMember,
    ]
    serializer_class = BoardSerializer

    def get_queryset(self):
        return Board.objects.filter(
            project__organization__members=self.request.user
        ).select_related(
            "project",
        ).prefetch_related(
            "columns",
        ).distinct()


class BoardColumnListCreateView(
    generics.ListCreateAPIView
):
    permission_classes = [IsAuthenticated]
    serializer_class = BoardColumnSerializer

    def get_queryset(self):
        return BoardColumn.objects.filter(
            board__project__organization__members=self.request.user
        ).select_related(
            "board",
        ).distinct()

    def perform_create(self, serializer):
        board = serializer.validated_data["board"]

        if not board.project.organization.members.filter(
            id=self.request.user.id
        ).exists():
            from rest_framework.exceptions import PermissionDenied

            raise PermissionDenied(
                "شما عضو سازمان این پروژه نیستید."
            )

        serializer.save()


class BoardColumnDetailView(
    generics.RetrieveUpdateDestroyAPIView
):
    permission_classes = [IsAuthenticated]
    serializer_class = BoardColumnSerializer

    def get_queryset(self):
        return BoardColumn.objects.filter(
            board__project__organization__members=self.request.user
        ).select_related(
            "board",
        ).distinct()