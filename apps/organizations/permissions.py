from rest_framework.permissions import BasePermission


class IsOrganizationMember(BasePermission):
    message = "شما عضو این سازمان نیستید."

    def has_object_permission(
        self,
        request,
        view,
        obj
    ):
        if obj.owner == request.user:
            return True

        return obj.members.filter(
            id=request.user.id
        ).exists()


class IsOrganizationOwner(BasePermission):
    message = "فقط مالک سازمان اجازه این عملیات را دارد."

    def has_object_permission(
        self,
        request,
        view,
        obj
    ):
        return obj.owner == request.user