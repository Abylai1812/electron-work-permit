"""Модуль которые есть вспомогательные функции.
"""

from django.utils import timezone

from workpermit.models import CrewComposition, WorkPermit, SignedParameters, CustomUser, Signature
from django.db import IntegrityError, transaction

from workpermit.errors import (
    NumberWorkPermitError,
    StatusWorkPermitError,
    CrewCompositionWorkPermitError,
    SignatureDuplicateError,
    SignatureStatusError,
    SignatureStageError,
    SignatureTaskAbsentError
)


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

def update_work_permit(validated_data, instance):
    crew_compositions_data = validated_data.pop('crew_compositions', None)
    append_id = set()

    try:
        with transaction.atomic():
            instance = WorkPermit.objects.select_for_update().get(id=instance.id)
            if crew_compositions_data is not None:
                old_member_ids = set(instance.crew_compositions.values_list('user_id', flat=True))
                new_member_ids = {item['user'].id for item in crew_compositions_data}
                delete_id = old_member_ids - new_member_ids
                append_id = new_member_ids - old_member_ids
                instance.crew_compositions.filter(user_id__in=delete_id).delete()
                crew_composition_append_data =  [
                    item for item in crew_compositions_data if item['user'].id in append_id
                ]
                create_crew_compositions_set(instance, crew_composition_append_data)

            for attr,value in validated_data.items():
                setattr(instance, attr, value)

            instance.save()
            return instance

    except IntegrityError as exc:
        if not instance.crew_compositions.filter(user_id__in=append_id).exists():
            raise
        raise CrewCompositionWorkPermitError('Ошибка! Нарушено целостность членов бригады!') from exc

def get_data_role_users(work_permit): # здесь надо написать что пользователи если для двух ролей 
    model = SignedParameters.Role     # один пользователь оптимизировать их тоже, эта не ошибка так можно
    roles = [
        ('fers_mandatory', model.FERS, 'fers_user'),
        ('grs_mandatory', model.GRS, 'grs_user')
    ]
    data = { # здесь мне оптимизировать добавив select_related для всех полей кроме бригады
        model.PERMIT_HOLDER: (work_permit.permit_holder,),
        model.PERMIT_ISSUER: (work_permit.permit_issuer,),
        model.RESPONSIBLE_MANAGER: (work_permit.responsible_manager,),
        model.PERMIT_APPROVER: (work_permit.permit_approver,),
        model.CREW_MEMBER: 
            CustomUser.objects.filter(crew_compositions__work_permit=work_permit)
    }
    if work_permit.another_department_mandatory:
        data[model.ANOTHER_DEPARTMENT] = CustomUser.objects.filter(
            another_departments__work_permit=work_permit
        )
    for mandatory_attr, model_key, user_attr in roles:  
        if getattr(work_permit, mandatory_attr):
            user = getattr(work_permit, user_attr)
            if user is None:
                raise # написать класс для ошибки
            data[model_key] = (user,)
    return data

def create_signature_set(work_permit, stage):
    role_list = [
        SignedParameters(
            user=value,
            work_permit=work_permit,
            role=key,
            stage=stage,
        )for key, values in get_data_role_users(work_permit).items() for value in values 
    ]
    SignedParameters.objects.bulk_create(role_list)

def create_task_signature(work_permit):
    status = WorkPermit.StatusWorkPermit
    stage = SignedParameters.Stage.APPROVAL
    with transaction.atomic():
        work_permit = WorkPermit.objects.select_for_update().get(id=work_permit.id)
        if work_permit.status == status.DRAFT:
            create_signature_set(work_permit, stage=stage)
            work_permit.status = status.APPROVAL
            work_permit.save(update_fields=['status'])
        else:
            raise StatusWorkPermitError('Ошибка! Статус наряда не соответсвует ожидаемому.')
    return (
        SignedParameters.objects
            .filter(work_permit=work_permit, stage=stage)
            .select_related('user__employee', 'signature')
            .order_by('id')
    )

def sign_task(work_permit, task_id, user):
    status = WorkPermit.StatusWorkPermit
    stage = SignedParameters.Stage
    with transaction.atomic():
        work_permit = WorkPermit.objects.select_for_update().get(id=work_permit.id)
        try:
            task = SignedParameters.objects.select_for_update().get( 
                id=task_id,
                user=user,
                work_permit=work_permit
            )
        except SignedParameters.DoesNotExist as error:
            raise SignatureTaskAbsentError(
                'Ошибка! Отсуствует задача для подписи или задача чужая.'
            ) from error
        if work_permit.status != status.APPROVAL: # здесь можно через словарь для продление и закрытие 
            raise SignatureStatusError('Ошибка! Статус наряда не соответсвует ожидаемому.')
        if task.stage != stage.APPROVAL:
            raise SignatureStageError('Ошибка! Этап не соответсвует ожидаемому.')
        if Signature.objects.filter(signed_parameters=task).exists():
            raise SignatureDuplicateError('Ошибка! Уже подписано.')
        signature = Signature.objects.create(signed_parameters=task)
        if not SignedParameters.objects.filter( # здесь нужен select_related 
            stage=stage.APPROVAL,
            work_permit=work_permit,
            signature__isnull=True,
        ).exists():
            work_permit.status = status.ACTIVE
            work_permit.save(update_fields=['status'])
        return signature
   