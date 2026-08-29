from django.urls import path

from apps.issue_types.views import (
    IssueTypeListCreateView,
    IssueTypeDetailView,
)


urlpatterns = [
    path(
        "",
        IssueTypeListCreateView.as_view(),
        name="issue-type-list-create",
    ),
    path(
        "<uuid:pk>/",
        IssueTypeDetailView.as_view(),
        name="issue-type-detail",
    ),
]