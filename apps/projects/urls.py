from django.urls import path

from apps.projects.views import (
    ProjectListCreateView,
    ProjectDetailView,
    ProjectStatsView,
    TaskListCreateView,
    TaskDetailView,
    CommentListCreateView,
    CommentDetailView,
)


urlpatterns = [
    # -------------------------
    # TASKS
    # -------------------------
    path(
        "tasks/",
        TaskListCreateView.as_view(),
        name="task-list-create",
    ),

    path(
        "tasks/<uuid:pk>/",
        TaskDetailView.as_view(),
        name="task-detail",
    ),

    path(
        "tasks/<uuid:task_id>/comments/",
        CommentListCreateView.as_view(),
        name="comment-list-create",
    ),

    # -------------------------
    # COMMENTS
    # -------------------------
    path(
        "comments/<uuid:pk>/",
        CommentDetailView.as_view(),
        name="comment-detail",
    ),

    # -------------------------
    # PROJECTS
    # -------------------------
    path(
        "",
        ProjectListCreateView.as_view(),
        name="project-list-create",
    ),

    path(
        "<slug:slug>/stats/",
        ProjectStatsView.as_view(),
        name="project-stats",
    ),

    path(
        "<slug:slug>/",
        ProjectDetailView.as_view(),
        name="project-detail",
    ),
]