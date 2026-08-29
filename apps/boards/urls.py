from django.urls import path

from apps.boards.views import (
    BoardColumnDetailView,
    BoardColumnListCreateView,
    BoardDetailView,
    BoardListCreateView,
)


urlpatterns = [
    path(
        "columns/",
        BoardColumnListCreateView.as_view(),
        name="board-column-list-create",
    ),
    path(
        "columns/<uuid:pk>/",
        BoardColumnDetailView.as_view(),
        name="board-column-detail",
    ),
    path(
        "",
        BoardListCreateView.as_view(),
        name="board-list-create",
    ),
    path(
        "<uuid:pk>/",
        BoardDetailView.as_view(),
        name="board-detail",
    ),
]