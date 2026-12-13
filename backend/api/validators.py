"""Файл которые выполняют валидацию данных."""


from collections import Counter

from django.utils import timezone
from rest_framework import serializers

from workpermit.models import Position, WorkType, SignedParameters, CustomUser
from workpermit.utils.constants import DAY_START, DAY_END, NIGHT_END, NIGHT_START


def validate_user_is_active(user):
    if not user.is_active:
        raise serializers.ValidationError(
            'Пользователь не активен.'
        )
    if not user.employee.is_active:
        raise serializers.ValidationError(
            'Сотрудник не активен.'
        )

def validate_user_is_engineer(user):
    if user.employee.position.category != Position.CategoryPosition.ETS:
        raise serializers.ValidationError(
            'Сотрудник не является инженером.'
        )
# ниже здесь повторение
def validate_user_role_fers(user):
    if user.employee.position.role_work_permits == SignedParameters.Role.FERS:
        raise serializers.ValidationError(
            'Сотрудник не является ПАСЧ.'
        )

def validate_user_role_grs(user):
    if user.employee.position.role_work_permits == SignedParameters.Role.GRS:
        raise serializers.ValidationError(
            'Сотрудник не является ГСС.'
        )

def validate_membership(child, parent, parent_field):
    if child and parent and getattr(
        child, f'{parent_field}_id'  # parent_field - значит это поле модели дочерного элемента который ссылается на родителя
    ) != parent.id: 
        raise serializers.ValidationError(    
            f'{child} не относится к {parent}'
        )

def validate_no_duplicate_users(value, crew_member):
    users = [item['user'] for item in value] 
    counts = Counter(users)
    duplicates = [user for user, count in counts.items() if count > 1]

    if duplicates:
        names = ", ".join(item.get_full_name() for item in duplicates)
        raise serializers.ValidationError(
            f'{crew_member} повторяются: {names}'
    )

def validate_no_intersection(crew_composition_set, member_another_department_set):
    intersection = crew_composition_set & member_another_department_set
    if not intersection:
        return
    users = CustomUser.objects.filter(id__in=intersection).select_related('employee')
    names = ", ".join(item.get_full_name() for item in users)
    raise serializers.ValidationError(
        f'Пользователи {names} есть и в составе бригады и в составе другого отдела.'
    )

def validate_start_datetime_not_in_past(data, start_datetime):
    if 'work_start_datetime' in data and start_datetime < timezone.now():
        raise serializers.ValidationError(
            f'Время {start_datetime} не может быть в прошлом.'
        )

def validate_end_date_after_start_date(end_datetime, start_datetime):
    if end_datetime <= start_datetime:
        raise serializers.ValidationError(
            f'Время {start_datetime} не может быть больше {end_datetime}.'
        )

def validate_shift_window(start_datetime, end_datetime): # разбери как работает полностью каждую строчку
    start_t = timezone.localtime(start_datetime).time()
    end_t = timezone.localtime(end_datetime).time()
    # правило окончания наряда.
    # Одна смена: окончание в любое время внутри смены, продление запрещено.
    # Несколько смен: окончание только в конце смены (20:00 / 08:00),
    # иначе последнее окно продления выйдет за work_end_datetime.
    # Пока не реализовано: get_next_window бросает ExtensionLimitExceededError.
    if DAY_START <= start_t < DAY_END:
        if not (DAY_START < end_t <= DAY_END):
            raise  serializers.ValidationError(
                'Для дневного наряда окончание должно быть в промежутке после 08:00 до 20:00.'
            )
    else:
        if not (end_t > NIGHT_START or end_t <= NIGHT_END):
            raise  serializers.ValidationError(
                'Для ночного наряда окончание должно быть в промежутке после 20:00 до 08:00.'
            )

def validate_permit_holder_not_issuer(permit_holder, permit_issuer):
    if permit_holder == permit_issuer:
        raise serializers.ValidationError(
            'Допускающий к работе и производитель работ не могут быть одним человеком.'
        )

def validate_mandatory_safety_services(work_type, mandatory, work_type_field):
    if getattr(work_type, work_type_field) and not mandatory:
        verbose_name = WorkType._meta.get_field(work_type_field).verbose_name
        raise serializers.ValidationError(
            f'{verbose_name} обязателен для этого типа работ.'
        )

def validate_safety_services_user(mandatory, service_user, verbose_name):
    if mandatory and not service_user:
        raise serializers.ValidationError(
            f'Выберите пользователя {verbose_name}.'
        )
    if not mandatory and service_user:
        raise serializers.ValidationError(
            f'Выберите сотрудника {verbose_name} обязательным.'
        )

def validate_air_analysis_mandatory(mandatory, air_analysis_mandatory, verbose_name):
    if mandatory and not air_analysis_mandatory:
        raise serializers.ValidationError(
            f'Анализ воздушной среды обязателен для {verbose_name}'
        )





