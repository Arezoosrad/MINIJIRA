from django.urls import path

from apps.sprints.views import (
    SprintListCreateView,
    SprintDetailView,
)


urlpatterns = [
    path(
        "",
        SprintListCreateView.as_view(),
        name="sprint-list-create",
    ),
    path(
        "<uuid:pk>/",
        SprintDetailView.as_view(),
        name="sprint-detail",
    ),
]