"""Сериализаторы для API для проекта WorkPermit.

Модуль содержит сериализаторы для преобразования моделей Django
в JSON-формат и обратно для REST API.
"""


from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.utils import timezone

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
    Employee,
    CrewComposition,
    WorkPermit,
)
from api.validators import validate_user_is_active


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
        """Мета-класс для настройки сериализатора EmployeeSerializer."""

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
        """Мета-класс для настройки сериализатора UserSerializer."""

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
        """Мета-класс для настройки сериализатора MeSerializer."""

        model = User
        fields = (
            'uin',
            'employee',
            'system_role'
        )
        read_only_fields = ('system_role',)


class CrewCompositionSerializer(serializers.ModelSerializer):
    """Сериализатор члена рабочий бригады."""

    def validate_user(self, user):
        validate_user_is_active(user)
        return user

    class Meta:
        """Мета-класс для настройки сериализатора CrewCompositionSerializer."""

        model = CrewComposition
        fields = (
            'id',
            'user',
            'last_name',
            'first_name',
            'middle_name',
            'organization',
            'department',
            'section',
            'position',
            'signed_at'
        )
        read_only_fields = (
            'id',
            'last_name',
            'first_name',
            'middle_name',
            'organization',
            'department',
            'section',
            'position',
            'signed_at'
        )


class WorkPermitCreateUpdateSerializer(serializers.ModelSerializer):
    """Сериализатор создание и обноаление наряд-допуска."""

    crew_compositions = CrewCompositionSerializer(many=True)

    def validate_permit_holder(self, permit_holder):
        validate_user_is_active(permit_holder)
        return permit_holder

    def validate_permit_issuer(self, permit_issuer):
        validate_user_is_active(permit_issuer)
        return permit_issuer

    def validate_responsible_manager(self, responsible_manager):
        validate_user_is_active(responsible_manager)
        return responsible_manager

    def validate_permit_approver(self, permit_approver):
        validate_user_is_active(permit_approver)
        return permit_approver

    def validate(self, data): # здесь надо разобраться откуда берутся 
        def get_value(field): # отличие data['поле'] и data.get('поле') и self.instance.поле
            if field in data:
                return data[field]
            if self.instance is not None:
                return getattr(self.instance, field)
            return None
    
        start_datetime = get_value('work_start_datetime')
        end_datetime = get_value('work_end_datetime')
        permit_holder = get_value('permit_holder')
        permit_issuer = get_value('permit_issuer')

        if 'work_start_datetime' in data and start_datetime < timezone.now():
            raise serializers.ValidationError(
                f'Время {start_datetime} не может быть в прошлом.'
            )
        if end_datetime <= start_datetime:
            raise serializers.ValidationError(
                f'Время {end_datetime} не может быть больше {start_datetime} работы.'
            )
        if permit_holder == permit_issuer:
            raise serializers.ValidationError(
                'Допускающий к работе и производитель работ не могут быть одним человеком.'
            )

        return data

    # здесь нужно написать общий валидатор:
    #  - даты: начало не в прошлом, окончание позже начала; - сделано
    #  - отдел принадлежит организации, подразделение принадлежит отделу;
    #  - производитель и допускающий не совпадают  - сделано
    #  - обязательные требования вида работ включаются автоматически;
    #  - в бригаде нет дублей (БП-31);
    #  - рабочий в эти даты не состоит в другом наряде (7.5).

    class Meta:
        """Мета-класс для настройки сериализатора WorkPermitCreateUpdateSerializer."""
        model = WorkPermit
        fields = (
            'work_type',
            'organization',
            'department',
            'section',
            'permit_holder',
            'permit_issuer',
            'responsible_manager',
            'permit_approver',
            'work_location',
            'work_description',
            'work_start_datetime',
            'work_end_datetime',
            'air_analysis_mandatory',
            'fers_mandatory',
            'grs_mandatory',
            'another_department_mandatory',
            'crew_compositions',
            'number',
            'creator',
            'status',
            'created_at',
        )
        read_only_fields = (
            'number',
            'creator',
            'status',
            'created_at',
        )