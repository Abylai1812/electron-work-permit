"""Файл которые выполняют валидацию данных."""


from collections import Counter

from django.utils import timezone
from rest_framework import serializers

from workpermit.models import Position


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

def validate_membership(child, parent, parent_field):
    if child and parent and getattr(
        child, f'{parent_field}_id'  # parent_field - значит это поле модели дочерного элемента который ссылается на родителя
    ) != parent.id: 
        raise serializers.ValidationError(    
            f'{child} не относится к {parent}'
        )

def validate_no_duplicate_users(value):
    users = [item['user'] for item in value] 
    counts = Counter(users)
    duplicates = [user for user, count in counts.items() if count > 1]

    if duplicates:
        names = ", ".join(item.get_full_name() for item in duplicates)
        raise serializers.ValidationError(
            f'Члены бригады повторяются: {names}'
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

def validate_permit_holder_not_issuer(permit_holder, permit_issuer):
    if permit_holder == permit_issuer:
        raise serializers.ValidationError(
            'Допускающий к работе и производитель работ не могут быть одним человеком.'
        )
