from django.urls import path

from apps.labels.views import (
    LabelListCreateView,
    LabelDetailView,
)

urlpatterns = [
    path(
        "",
        LabelListCreateView.as_view(),
        name="label-list-create",
    ),
    path(
        "<uuid:pk>/",
        LabelDetailView.as_view(),
        name="label-detail",
    ),
]