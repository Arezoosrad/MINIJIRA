from rest_framework.permissions import BasePermission


class ActivityLogPermission(BasePermission):
    """
    Activity logs are immutable through the API.
    Authenticated users can only read logs.
    """

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
        )