from rest_framework.permissions import BasePermission


class ArticleOwnerPermission(BasePermission):
    message = "فقط نویسنده مقاله اجازه انجام این عملیات را دارد."

    def has_object_permission(self, request, view, obj):
        return obj.author == request.user