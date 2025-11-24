from rest_framework import permissions


class IsActiveEmployee(permissions.BasePermission):
    """
    Разрешение только для активных сотрудников
    """

    def has_permission(self, request, view):
        return bool(
            request.user and
            request.user.is_authenticated and
            request.user.is_active
        )

    def has_object_permission(self, request, view, obj):
        # Разрешаем доступ к объекту только активным сотрудникам
        return bool(
            request.user and
            request.user.is_authenticated and
            request.user.is_active
        )