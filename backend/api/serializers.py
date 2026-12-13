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
    Employee,
    CrewComposition,
    WorkPermit,
    SignedParameters,
    MemberOfAnotherDepartment,
    CustomUser,
    AirQualityParameters,
    Extension
)

from api.validators import (
    validate_user_is_active,
    validate_membership,
    validate_no_duplicate_users,
    validate_start_datetime_not_in_past,
    validate_end_date_after_start_date,
    validate_permit_holder_not_issuer,
    validate_user_is_engineer,
    validate_mandatory_safety_services,
    validate_safety_services_user,
    validate_air_analysis_mandatory,
    validate_user_role_fers,
    validate_user_role_grs,
    validate_no_intersection,
    validate_shift_window
)
from api.exception import (
    UniqueNumberError,
    CrewCompositionError,
    WorkPermitUpdateStatusError
)
from workpermit.utils.services import (
    create_work_permit_with_crew, 
    update_work_permit
)
from workpermit.errors import (
    NumberWorkPermitError,
    CrewCompositionWorkPermitError,
    StatusWorkPermitError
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
        'fers_mandatory', 'grs_mandatory', 'member_another_department_mandatory'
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
        )


class MeSerializer(serializers.ModelSerializer):
    """Сериализатор профиля текущего пользователя (/users/me/)."""

    employee = EmployeeSerializer(read_only=True)

    class Meta:
        """Мета-класс для настройки сериализатора MeSerializer."""

        model = User
        fields = (
            'uin',
            'employee',
        )
        read_only_fields = ('uin',)


class CrewCompositionSerializer(serializers.ModelSerializer):
    """Сериализатор члена рабочий бригады."""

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
        )

    def validate_user(self, user):
        validate_user_is_active(user)
        return user


class MemberOfAnotherDepartmentSerializer(serializers.ModelSerializer):
    """Сериализатор члена другого отдела."""
    
    class Meta:
        """Мета-класс для настройки сериализатора MemberOfAnotherDepartmentSerializer."""

        model = MemberOfAnotherDepartment
        fields = CrewCompositionSerializer.Meta.fields
        read_only_fields = CrewCompositionSerializer.Meta.read_only_fields

    def validate_user(self, user):
        validate_user_is_active(user)
        return user


class WorkPermitCreateUpdateSerializer(serializers.ModelSerializer):
    """Сериализатор создание и обноаление наряд-допуска."""

    crew_compositions = CrewCompositionSerializer(many=True, allow_empty=False)
    member_another_departments = MemberOfAnotherDepartmentSerializer(
        many=True,
        required=False
    )

    class Meta:
        """Мета-класс для настройки сериализатора WorkPermitCreateUpdateSerializer."""
        model = WorkPermit
        fields = (
            'id',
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
            'member_another_department_mandatory',
            'crew_compositions',
            'number',
            'creator',
            'status',
            'created_at',
            'fers_user',
            'grs_user',
            'member_another_departments',
            'laboratory_technician'
        )
        read_only_fields = (
            'id',
            'number',
            'creator',
            'status',
            'created_at',
        )

    # здесь нужно написать общий валидатор:
    #  - даты: начало не в прошлом, окончание позже начала; - сделано
    #  - отдел принадлежит организации, подразделение принадлежит отделу; - сделано
    #  - производитель и допускающий не совпадают  - сделано
    #  - обязательные требования вида работ включаются автоматически;
    #  - в бригаде нет дублей (БП-31); - сделано
    #  - рабочий в эти даты не состоит в другом наряде (7.5).

    def validate_permit_holder(self, permit_holder):
        validate_user_is_active(permit_holder)
        validate_user_is_engineer(permit_holder)
        return permit_holder

    def validate_permit_issuer(self, permit_issuer):
        validate_user_is_active(permit_issuer)
        validate_user_is_engineer(permit_issuer)
        return permit_issuer

    def validate_responsible_manager(self, responsible_manager):
        validate_user_is_active(responsible_manager)
        validate_user_is_engineer(responsible_manager)
        return responsible_manager

    def validate_permit_approver(self, permit_approver):
        validate_user_is_active(permit_approver)
        validate_user_is_engineer(permit_approver)
        return permit_approver

    def validate_crew_compositions(self, value):
        validate_no_duplicate_users(value, 'Член бригады')
        return value

    def validate_member_another_departments(self, value):
        validate_no_duplicate_users(value, 'Член другого отдела')
        return value

    def validate_fers_user(self, fers_user):
        validate_user_role_fers(fers_user)
        return fers_user

    def validate_grs_user(self, grs_user):
        validate_user_role_grs(grs_user)
        return grs_user

    # здесь надо проверка что ЛАБОРАНТ,ПАСЧ,ГСС пользователи активны 

    def validate(self, data): # здесь надо разобраться откуда берутся 
        def get_value(field): # отличие data['поле'] и data.get('поле') и self.instance.поле
            if field in data:
                return data[field]
            if self.instance is not None:
                return getattr(self.instance, field)
            return None

        # def get_users_ids(field):
        #     if field in data:
        #         return {item['user'].id for item in data[field]}
        #     if self.instance is not None:
        #         return set(
        #             getattr(self.instance, field).filter(
        #     extension__isnull=True).values_list('user_id', flat=True)
        #         )
        #     return set()
        def get_users_ids(field, existing_qs=None):
            if field in data:
                return {item['user'].id for item in data[field]}
            if existing_qs is not None:
                return set(existing_qs.values_list('user_id', flat=True))
            return set()

        crew_qs = (
            self.instance.crew_compositions.filter(extension__isnull=True)
            if self.instance else None
        )
        another_dept_qs = (
            self.instance.member_another_departments.filter(extension__isnull=True)
            if self.instance else None
        )
    
        start_datetime = get_value('work_start_datetime')
        end_datetime = get_value('work_end_datetime')
        permit_holder = get_value('permit_holder')
        permit_issuer = get_value('permit_issuer')
        organization = get_value('organization')
        department = get_value('department')
        section = get_value('section')
        work_type = get_value('work_type')
        fers_mandatory = get_value('fers_mandatory')
        fers_user = get_value('fers_user')
        grs_user = get_value('grs_user')
        grs_mandatory = get_value('grs_mandatory')
        air_analysis_mandatory = get_value('air_analysis_mandatory')
        laboratory_technician = get_value('laboratory_technician')
        member_another_department_mandatory = get_value('member_another_department_mandatory')
        # member_another_department_set = get_users_ids('member_another_departments')
        # crew_composition_set = get_users_ids('crew_compositions')
        member_another_department_set = get_users_ids('member_another_departments', another_dept_qs)
        crew_composition_set = get_users_ids('crew_compositions', crew_qs)

        validate_membership(department, organization, 'organization')
        validate_membership(section, department, 'department')
        validate_start_datetime_not_in_past(data, start_datetime)
        validate_end_date_after_start_date(end_datetime, start_datetime)
        validate_shift_window(start_datetime, end_datetime)
        validate_permit_holder_not_issuer(permit_holder, permit_issuer)
        validate_mandatory_safety_services(work_type, fers_mandatory, 'fers_mandatory')
        validate_mandatory_safety_services(work_type, grs_mandatory, 'grs_mandatory')
        validate_mandatory_safety_services(work_type, air_analysis_mandatory, 'air_analysis_mandatory')
        validate_safety_services_user(fers_mandatory, fers_user, 'ПАСЧ')
        validate_safety_services_user(grs_mandatory, grs_user, 'ГСС')
        validate_safety_services_user(
            member_another_department_mandatory,
            member_another_department_set,
            'Член другой организации' 
        )
        validate_safety_services_user(
            air_analysis_mandatory,
            laboratory_technician,
            'Лаборант анализ воздуха'
        )
        validate_no_intersection(crew_composition_set, member_another_department_set)
        validate_air_analysis_mandatory(fers_mandatory, air_analysis_mandatory, 'ПАСЧ')
        validate_air_analysis_mandatory(grs_mandatory, air_analysis_mandatory, 'ГСС')

        return data

    def create(self, validated_data):
        try:
            return create_work_permit_with_crew(validated_data)
        except NumberWorkPermitError as error:
            raise UniqueNumberError() from error

    def update(self, instance, validated_data):
        try:
            return update_work_permit(validated_data=validated_data, instance=instance)
        except CrewCompositionWorkPermitError as error:
            raise CrewCompositionError() from error
        except StatusWorkPermitError as error:
            raise WorkPermitUpdateStatusError() from error


class SignedParametersSerializer(serializers.ModelSerializer):
    """Сериализатор параметров подписи."""

    full_name = serializers.CharField(source='user.get_full_name')
    is_signed = serializers.SerializerMethodField()
    signed_at = serializers.SerializerMethodField()

    class Meta:
        """Мета-класс для настройки сериализатора SignedParametersSerializer."""
        model = SignedParameters
        fields = (
            'id',
            'user',
            'full_name',
            'role',
            'stage',
            'created_at',
            'is_signed',
            'signed_at'
        )
        read_only_fields = fields

    def get_is_signed(self, obj):
        return hasattr(obj, 'signature')

    def get_signed_at(self, obj):
        if not hasattr(obj, 'signature'):
            return None
        return obj.signature.completed_at


class MyTasksToSignSerializer(serializers.ModelSerializer):
    """Сериализатор задачи на подпись."""

    class Meta:
            """Мета-класс для настройки сериализатора MyTasksToSignSerializer."""
            model = SignedParameters
            fields = (
                'id',
                'work_permit',
                'role'
            )
            read_only_fields = fields


class AirQualityParametersSerializer(serializers.ModelSerializer):
    """Сериализатор анализ воздушной среды."""

    class Meta:
        """Мета-класс для настройки сериализатора AirQualityParametersSerializer."""
        model = AirQualityParameters
        fields = (
            'id',
            'air_quality_monitor',
            'name',
            'measurement_unit',
            'airborne_concentration',
            'permissible_concentration'
        )

class EnterAirAnalysisSerializer(serializers.Serializer):

    air_quality_parameters = AirQualityParametersSerializer(many=True, allow_empty=False)

    # def validate_air_quality_parameters(self): # напиши полностью
    #     pass


class ExtensionSerializer(serializers.ModelSerializer):
    """Сериализатор продление наряд-допуска."""

    crew_compositions = CrewCompositionSerializer(many=True, allow_empty=False)
    member_another_departments = MemberOfAnotherDepartmentSerializer(
        many=True, required=False
    )

    class Meta:
        """Мета-класс для настройки сериализатора ExtensionSerializer."""
        model = Extension
        fields = (
            'id',
            'work_permit',
            'laboratory_technician',
            'number',
            'work_start_datetime',
            'work_end_datetime',
            'crew_compositions',
            'member_another_departments',

        )
        read_only_fields = (
            'id',
            'work_permit',
            'number',
            'work_start_datetime',
            'work_end_datetime',
        )

    def validate_laboratory_technician(self, laboratory_technician):
        validate_user_is_active(laboratory_technician)
        return laboratory_technician

    def validate_crew_compositions(self, value):
        validate_no_duplicate_users(value, 'Член бригады')
        return value

    def validate_member_another_departments(self, value):
        validate_no_duplicate_users(value, 'Член другого отдела')
        return value

    def create(self, validated_data):
        pass

    def update(self, instance, validated_data):
       pass
    

    # def validate(self, data):
    #     def get_value(field):
    #         if field in data:
    #             return data[field]
    #         if self.instance is not None:
    #             return getattr(self.instance, field)
    #         return None

    #     start_datetime = get_value('work_start_datetime')
    #     end_datetime = get_value('work_end_datetime')

    #     validate_start_datetime_not_in_past(data, start_datetime)
    #     validate_end_date_after_start_date(end_datetime, start_datetime)

        #return data







