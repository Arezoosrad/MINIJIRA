from rest_framework.permissions import BasePermission


class NotificationPermission(BasePermission):
    """
    Users can only access their own notifications.
    Notifications cannot be created or deleted through the API.
    """

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
        )

    def has_object_permission(self, request, view, obj):
        return obj.recipient_id == request.user.id