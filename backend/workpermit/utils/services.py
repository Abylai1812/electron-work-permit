"""Модуль которые есть вспомогательные функции.
"""

from django.utils import timezone

from workpermit.models import CrewComposition, WorkPermit
from django.db import IntegrityError, transaction

from workpermit.errors import NumberWorkPermitError


def get_data_users(user): # надо оптимизировать запросы position,section,department,organization
    employee = user.employee # но именно где писать ? select_related()
    data = {
        'last_name': employee.last_name,
        'first_name': employee.first_name,
        'middle_name': employee.middle_name,
        'position': employee.position.name,
        'section': employee.section.name,
        'department': employee.section.department.name,
        'organization': employee.section.department.organization.name,
    }   
    return data

def create_crew_compositions_set(work_permit, crew_compositions):

    crew_compositions_list = [
        CrewComposition(
            user=item['user'],
            work_permit=work_permit,
            **get_data_users(item['user']),
        ) for item in crew_compositions
    ]
    CrewComposition.objects.bulk_create(crew_compositions_list)


def create_work_permit_with_crew(validated_data):
    crew_compositions_data = validated_data.pop('crew_compositions')
    current_year = timezone.now().year
    attempts = 3

    while attempts > 0:
        try: 
            with transaction.atomic():
                last_permit = (
                    WorkPermit.objects.filter(created_at__year=current_year)
                    .order_by('-id')
                    .first()
                )
                if last_permit and last_permit.number:
                    last_number_int = int(last_permit.number.split('-')[-1])
                    new_number = last_number_int + 1
                else:
                    new_number = 1
                generate_number =  f'НД-{current_year}-{new_number:04d}'

                work_permit = WorkPermit.objects.create(
                    number=generate_number,
                    **validated_data
                )
                create_crew_compositions_set(work_permit, crew_compositions_data)
                return work_permit
    
        except IntegrityError as exc:
            if not WorkPermit.objects.filter(number=generate_number).exists():
                raise
            attempts -= 1
            if attempts:
                continue
            raise NumberWorkPermitError('Ошибка! Номер занят для создание!') from exc

