"""Permissions(права доступа) для приложения worked_permit.

Содержит permissions для наряд-допуска,.
"""

from rest_framework import permissions

from workpermit.models import Position


class IsEngineer(permissions.BasePermission):
    """Общепроектный пермишен для наряд-допуска."""

    message = 'Наряд доступен работникам категории ИТР!'

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated 
            and request.user.employee.position.category == Position.CategoryPosition.ETS
        )


class IsCreatorOrReadOnly(IsEngineer, permissions.BasePermission):
    """Изменение доступно только создателю наряд-допуска."""

    message = 'Изменение чужой записи запрещено!'

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return (
            obj.creator == request.user
        )


class IsCrewMember(permissions.BasePermission):
    """Предоставляет доступ к наряду только участникам связанной бригады."""

    message = 'Доступ запрещен! Пользователь не состоит в этой бригаде.'

    def has_permission(self, request, view):
        return request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        return obj.crew_compositions.filter(user=request.user).exists() # здесь нужно рядом с crew_compositions нужен member_another_departments

