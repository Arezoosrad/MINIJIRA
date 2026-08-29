from rest_framework.permissions import BasePermission


class IsProjectMember(BasePermission):
    message = "شما عضو پروژه نیستید."

    def has_object_permission(self, request, view, obj):
        project = obj.project

        return (
            project.owner == request.user
            or project.members.filter(
                id=request.user.id
            ).exists()
            or project.organization.members.filter(
                id=request.user.id
            ).exists()
        )