from django.urls import path

from apps.attachments.views import (
    AttachmentDetailView,
    AttachmentListCreateView,
)


urlpatterns = [
    path(
        "tasks/<uuid:task_id>/attachments/",
        AttachmentListCreateView.as_view(),
        name="attachment-list-create",
    ),
    path(
        "attachments/<uuid:pk>/",
        AttachmentDetailView.as_view(),
        name="attachment-detail",
    ),
]