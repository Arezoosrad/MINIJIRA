from rest_framework.permissions import BasePermission


class IsSprintProjectMember(BasePermission):
    message = "شما عضو پروژه نیستید."

    def has_object_permission(self, request, view, obj):
        return obj.project.organization.members.filter(
            id=request.user.id
        ).exists()


class IsSprintProjectOwner(BasePermission):
    message = "فقط مالک پروژه اجازه این عملیات را دارد."

    def has_object_permission(self, request, view, obj):
        return obj.project.owner == request.user