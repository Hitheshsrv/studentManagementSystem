from rest_framework.permissions import BasePermission


class IsAdminOrReadOnly(BasePermission):
    """
    Custom permission to only allow admins to edit objects.
    """
    def has_permission(self, request, view):
        if request.method in ['GET', 'HEAD', 'OPTIONS']:
            return True
        return request.user and request.user.role == 'admin'


class IsAdmin(BasePermission):
    """
    Custom permission to only allow admins.
    """
    def has_permission(self, request, view):
        return request.user and request.user.role == 'admin'


class IsTeacherOrAdmin(BasePermission):
    """
    Custom permission to only allow teachers and admins.
    """
    def has_permission(self, request, view):
        return request.user and request.user.role in ['teacher', 'admin']