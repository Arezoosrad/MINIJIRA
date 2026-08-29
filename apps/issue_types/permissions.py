from rest_framework.permissions import BasePermission


class IsIssueTypeOrganizationMember(BasePermission):
    message = "شما عضو این سازمان نیستید."

    def has_object_permission(self, request, view, obj):
        return obj.organization.members.filter(
            id=request.user.id
        ).exists()


class IsIssueTypeOrganizationOwner(BasePermission):
    message = "فقط مالک سازمان اجازه این عملیات را دارد."

    def has_object_permission(self, request, view, obj):
        return obj.organization.owner == request.user