"""Файл которые выполняют валидацию данных."""

from rest_framework import serializers


def validate_user_is_active(user):
    if not user.is_active:
        raise serializers.ValidationError(
            'Пользователь не активен.'
        )
    if not user.employee.is_active:
        raise serializers.ValidationError(
            'Сотрудник не активен.'
        )
