from django.urls import path

from apps.workflows.views import (
    WorkflowDetailView,
    WorkflowListCreateView,
    WorkflowStatusDetailView,
    WorkflowStatusListCreateView,
    WorkflowTransitionDetailView,
    WorkflowTransitionListCreateView,
)


urlpatterns = [
    path(
        "statuses/",
        WorkflowStatusListCreateView.as_view(),
        name="workflow-status-list-create",
    ),
    path(
        "statuses/<uuid:pk>/",
        WorkflowStatusDetailView.as_view(),
        name="workflow-status-detail",
    ),
    path(
        "transitions/",
        WorkflowTransitionListCreateView.as_view(),
        name="workflow-transition-list-create",
    ),
    path(
        "transitions/<uuid:pk>/",
        WorkflowTransitionDetailView.as_view(),
        name="workflow-transition-detail",
    ),
    path(
        "",
        WorkflowListCreateView.as_view(),
        name="workflow-list-create",
    ),
    path(
        "<uuid:pk>/",
        WorkflowDetailView.as_view(),
        name="workflow-detail",
    ),
]