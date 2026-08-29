from django.shortcuts import render

# Create your views here.
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from rest_framework.viewsets import ReadOnlyModelViewSet

from .models import ActivityLog
from .permissions import ActivityLogPermission
from .serializers import ActivityLogSerializer


class ActivityLogViewSet(ReadOnlyModelViewSet):
    serializer_class = ActivityLogSerializer
    permission_classes = [ActivityLogPermission]

    queryset = (
        ActivityLog.objects
        .select_related("actor", "content_type")
        .all()
    )

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_fields = [
        "actor",
        "action",
        "content_type",
        "object_id",
    ]

    search_fields = [
        "description",
        "actor__username",
        "actor__email",
    ]

    ordering_fields = [
        "created_at",
        "updated_at",
        "action",
    ]

    ordering = ["-created_at"]