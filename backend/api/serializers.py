"""Сериализаторы для API для проекта WorkPermit.

Модуль содержит сериализаторы для преобразования моделей Django
в JSON-формат и обратно для REST API.
"""

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from workpermit.models import (
    Organization,
    Department,
    Section,
    WorkCategory,
    WorkType,
    Position,
    RoleWorkPermit,
    Employee
)


User = get_user_model()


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


class PositionSerializer(serializers.ModelSerializer):
    """Сериализатор для модели `Position`."""

    class Meta:
        """Мета-класс для настройки сериализатора PositionSerializer."""

        model = Position
        fields = ('id', 'name', 'category')


class RoleWorkPermitSerializer(serializers.ModelSerializer):
    """Сериализатор для модели `RoleWorkPermit`."""

    position = PositionSerializer(many=True, read_only=True)

    class Meta:
        """Мета-класс для настройки сериализатора PositionSerializer."""

        model = RoleWorkPermit
        fields = ('id', 'name', 'position')


class SignUpSerializer(serializers.Serializer):
    """Регистрация нового пользователя."""

    uin = serializers.CharField(
        required=True,
        min_length = 12,
        max_length=12,
        # здесь напишем валидатор для проверки ИИН 
        # 1) проверка века/пола и даты рождения - ?
        # 2) проверка контрольной суммы - обязательно
    )
    password = serializers.CharField(write_only=True)

    def validate_password(self, value):
        validate_password(value)
        return value

    def validate(self, data):
        uin = data['uin'].strip()
        data['uin'] = uin
    
        if (User.objects.filter(uin=uin).exists()):
            raise serializers.ValidationError(
                'Пользователь с таким ИИН уже существует.'
            )
        try:
            employee = Employee.objects.get(uin=uin)
        except Employee.DoesNotExist:
            raise serializers.ValidationError(
                {'uin': 'Сотрудник с таким ИИН не найден.'}
            )
        # здесь надо подумать стоит ли написать на проверку имени и фамилии совпадение со справочником Employee
        # или они должны автоматически подтянутся со справочником Employee
        # тогда нужно написать только иин и придумать пароль (повтором)
        
        data['employee'] = employee
        return data

    def save(self):
        employee = self.validated_data['employee']

        return User.objects.create_user(
            uin=self.validated_data['uin'],
            employee=employee,
            password=self.validated_data['password'],
        )


class EmployeeSerializer(serializers.ModelSerializer):
    """Сериалайзер для управление сотрудниками."""

    class Meta:
        model = Employee
        fields = (
            'id',
            'first_name',
            'last_name',
            'middle_name',
            'phone',
            'section',
            'position',
        )


class LoginSerializer(TokenObtainPairSerializer):
    """Сериалайзер для получения JWT-токена."""


class UserSerializer(serializers.ModelSerializer):
    """Админский сериалайзер управления пользователями."""

    employee = EmployeeSerializer(read_only=True)

    class Meta:
        model = User
        fields = (
            'uin',
            'employee',
            'system_role'
        )
        read_only_fields = ('system_role',)


class MeSerializer(serializers.ModelSerializer):
    """Сериализатор профиля текущего пользователя (/users/me/)."""

    employee = EmployeeSerializer(read_only=True)

    class Meta:
        model = User
        fields = (
            'uin',
            'employee',
            'system_role'
        )
        read_only_fields = ('system_role',)
