"""Сериализаторы для API для проекта WorkPermit.

Модуль содержит сериализаторы для преобразования моделей Django
в JSON-формат и обратно для REST API.
"""


from rest_framework import serializers

from workpermit.models import (
    Organization,
    Department,
    Section,
    WorkCategory,
    WorkType
)

class SectionSerializer(serializers.ModelSerializer):
    """Сериализатор для модели `Section`."""

    class Meta:
        """Мета-класс для настройки сериализатора SectionSerializer."""

        model = Section
        fields = ('id', 'name')


class DepartmentSerializer(serializers.ModelSerializer):
    """Сериализатор для модели `Department`."""

    sections = SectionSerializer(many=True, read_only=True)

    class Meta:
        """Мета-класс для настройки сериализатора  DepartmentSerializer."""

        model = Department
        fields = ('id', 'name', 'sections')


class OrganizationSerializer(serializers.ModelSerializer):
    """Сериализатор для модели `Organization`."""

    departments = DepartmentSerializer(many=True, read_only=True)

    class Meta:
        """Мета-класс для настройки сериализатора OrganizationSerializer."""

        model = Organization
        fields = ('id', 'name', 'departments')


class WorkTypeSerializer(serializers.ModelSerializer):
    """Сериализатор для модели `WorkType`."""

    class Meta:
        """Мета-класс для настройки сериализатора WorkTypeSerializer."""

        model = WorkType
        fields = (
        'id', 'name', 'air_analysis_mandatory',
        'fers_mandatory', 'grs_mandatory', 'another_department_mandatory'
        )


class WorkCategorySerializer(serializers.ModelSerializer):
    """Сериализатор для модели `WorkCategory`."""

    work_types = WorkTypeSerializer(many=True, read_only=True)

    class Meta:
        """Мета-класс для настройки сериализатора WorkCategorySerializer."""

        model = WorkCategory
        fields = ('id', 'name', 'work_types')
