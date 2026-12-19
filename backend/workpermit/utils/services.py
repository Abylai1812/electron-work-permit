"""Модуль которые есть вспомогательные функции.
"""

from django.utils import timezone
from django.db import IntegrityError, transaction

from workpermit.models import (
    CrewComposition,
    WorkPermit,
    SignedParameters,
    CustomUser,
    Signature,
    MemberOfAnotherDepartment,
    AirAnalysis,
    AirQualityParameters,
    Extension
)

from workpermit.errors import (
    NumberWorkPermitError,
    StatusWorkPermitError,
    CrewCompositionWorkPermitError,
    SignatureDuplicateError,
    SignatureStatusError,
    SignatureStageError,
    SignatureTaskAbsentError,
    AirAnalysisConsistencyError,
    AirQualityParametersEmptyError,
    AirAnalysisAbsentError,
    ExtensionWindowMissedError,
    ExtensionConsistencyError
)
from workpermit.utils.datetime_utils import get_next_window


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

def create_crew_compositions_set(work_permit, crew_compositions, extension=None):
    crew_compositions_list = [
        CrewComposition(
            user=item['user'],
            work_permit=work_permit,
            extension=extension,
            **get_data_users(item['user']),
        ) for item in crew_compositions
    ]
    CrewComposition.objects.bulk_create(crew_compositions_list)

# Функция повторяет что выше надо их переписать чтобы не было повторений
def create_member_another_department_set(work_permit, member_another_departments, extension=None): 
    member_another_department_list = [
        MemberOfAnotherDepartment(
            user=item['user'],
            work_permit=work_permit,
            extension=extension,
            **get_data_users(item['user']),
        ) for item in member_another_departments
    ]
    MemberOfAnotherDepartment.objects.bulk_create(member_another_department_list)

def create_work_permit_with_crew(validated_data):
    crew_compositions_data = validated_data.pop('crew_compositions')
    member_another_departments_data = validated_data.pop('member_another_departments', [])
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
                create_member_another_department_set(work_permit, member_another_departments_data)
                return work_permit
    
        except IntegrityError as exc:
            if not WorkPermit.objects.filter(number=generate_number).exists():
                raise
            attempts -= 1
            if attempts:
                continue
            raise NumberWorkPermitError('Ошибка! Номер занят для создание!') from exc

def update_crew(instance, validated_data, crew):
    crew_compositions_data = validated_data.pop(crew, None)
    crews = getattr(instance, crew)
    if crew_compositions_data is not None:
        old_member_ids = set(crews.filter(
            extension=None).values_list('user_id', flat=True
        ))
        new_member_ids = {item['user'].id for item in crew_compositions_data}
        delete_id = old_member_ids - new_member_ids
        append_id = new_member_ids - old_member_ids    
        crews.filter(user_id__in=delete_id, extension=None).delete()
        crew_composition_append_data =  [
            item for item in crew_compositions_data if item['user'].id in append_id
        ]
        return crew_composition_append_data
    return []

def update_crew_extension(last_ext, new_ext, user, crew):
    pass
    
def update_work_permit(validated_data, instance):
    try:
        with transaction.atomic():
            instance = WorkPermit.objects.select_for_update().get(id=instance.id)
            if instance.status not in (WorkPermit.StatusWorkPermit.DRAFT,):
                raise StatusWorkPermitError('Ошибка! Не соответсвует статус наряда для редактирование.')
               
            create_crew_compositions_set(instance, 
            update_crew(
                instance=instance,
                crew='crew_compositions',
                validated_data=validated_data
            ))
            create_member_another_department_set(instance,
            update_crew(
                instance=instance,
                crew='member_another_departments',
                validated_data=validated_data
            ))

            for attr,value in validated_data.items():
                setattr(instance, attr, value)

            instance.save()
            return instance

    except IntegrityError as exc: # оставляем так или меняем ?
        # if not instance.crew_compositions.filter(user_id__in=append_id).exists():
        #     raise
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
            CustomUser.objects.filter(
                crew_compositions__work_permit=work_permit,
                crew_compositions__extension__isnull=True
            )
    }
    if work_permit.member_another_department_mandatory:
        data[model.MEMBER_ANOTHER_DEPARTMENTS] = CustomUser.objects.filter(
            member_another_departments__work_permit=work_permit,
            member_another_departments__extension__isnull=True
        )
    if work_permit.air_analysis_mandatory:
        data[model.LABORATORY_TECHNICIAN] = (work_permit.laboratory_technician,)
   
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
            create_air_analysis(work_permit)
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
    role = SignedParameters.Role

    NEXT_STATUS = {
        stage.APPROVAL: status.ACTIVE,
        stage.EXTENSION: status.ACTIVE,
        stage.CLOSING: status.CLOSED,
    }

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
        # if task.stage != stage.APPROVAL:
        #     raise SignatureStageError('Ошибка! Этап не соответсвует ожидаемому.')
        if Signature.objects.filter(signed_parameters=task).exists():
            raise SignatureDuplicateError('Ошибка! Уже подписано.')
        if ( 
            task.role == role.LABORATORY_TECHNICIAN 
            and not AirQualityParameters.objects.filter(air_analysis__work_permit = work_permit).exists()
        ): # здесь надо подумать насчет повторного пост запроса от лаборанта или нельзя
            raise AirQualityParametersEmptyError('Отсуствует показатели анализа воздушной среды.')
        signature = Signature.objects.create(signed_parameters=task)
        if not SignedParameters.objects.filter(
            stage=task.stage,
            work_permit=work_permit,
            signature__isnull=True,
        ).exists():
            work_permit.status = NEXT_STATUS[task.stage]
            work_permit.save(update_fields=['status'])
        return signature
   
def create_air_analysis(work_permit):
    if bool(work_permit.air_analysis_mandatory) != bool(work_permit.laboratory_technician):
        raise AirAnalysisConsistencyError(
            'Нарушена целостность: статус обязательности анализа воздуха не совпадает с назначением лаборанта.'
        )
    if not work_permit.air_analysis_mandatory:
        return None
    return AirAnalysis.objects.create(work_permit=work_permit)

def create_air_analysis_parameters_set(air_analysis, air_quality_parameters): 
    air_quality_parameters_list = [
        AirQualityParameters(
            air_analysis=air_analysis,
            name=item['name'],
            air_quality_monitor=item['air_quality_monitor'],
            measurement_unit=item['measurement_unit'],
            permissible_concentration=item['permissible_concentration'],
            airborne_concentration=item['airborne_concentration']
        ) for item in air_quality_parameters
    ]
    AirQualityParameters.objects.bulk_create(air_quality_parameters_list)

def entry_of_analysis_results(user, work_permit, air_quality_parameters):
    status = WorkPermit.StatusWorkPermit
    stage = SignedParameters.Stage
    role = SignedParameters.Role.LABORATORY_TECHNICIAN
    with transaction.atomic():
        work_permit = WorkPermit.objects.select_for_update().get(id=work_permit.id)
        try:
            task = SignedParameters.objects.select_for_update().get( 
                user=user,
                work_permit=work_permit,
                role=role
            )
        except SignedParameters.DoesNotExist as error:
            raise SignatureTaskAbsentError(
                'Ошибка! Отсутствует задача для подписи или задача чужая.'
            ) from error
        if work_permit.status != status.APPROVAL: # здесь можно через словарь для продление и закрытие 
            raise SignatureStatusError('Ошибка! Статус наряда не соответсвует ожидаемому.')
        if task.stage != stage.APPROVAL:
            raise SignatureStageError('Ошибка! Этап не соответсвует ожидаемому.')
        if Signature.objects.filter(signed_parameters=task).exists():
            raise SignatureDuplicateError('Ошибка! Уже подписано.')
        try:
            air_analysis = work_permit.air_analyses.get()
        except AirAnalysis.DoesNotExist as error: # здесь надо изменить ошибку для будущего продления
            raise AirAnalysisAbsentError(
                'Ошибка! Отсуствует анализ воздушной среды.' 
            ) from error

        create_air_analysis_parameters_set(
            air_analysis=air_analysis,
            air_quality_parameters=air_quality_parameters
        )

def extend_work_permit(work_permit):
    status = WorkPermit.StatusWorkPermit
    with transaction.atomic():
        work_permit = WorkPermit.objects.select_for_update().get(id=work_permit.id)
        if work_permit.status == status.AWAITING_CONFIRMATION:
            extensions_count = work_permit.extensions.count()
            start,end = get_next_window(
                work_permit.work_start_datetime,
                work_permit.work_end_datetime,
                extensions_count
            )
            if start <= timezone.now():
                raise ExtensionWindowMissedError(
                    'Время начала следующей смены уже наступило или прошло.' 
                    'Продление невозможно — наряд-допуск необходимо закрыть.'
                )
            work_permit.status = status.EXTENSION
            work_permit.save(update_fields=['status'])
        else:
            raise StatusWorkPermitError('Ошибка! Статус наряда не соответсвует ожидаемому.')
        source_extension = (
            None
            if extensions_count == 0
            else work_permit.extensions.get(number=extensions_count)
        )
        extension = (
            Extension.objects.create(
                work_permit=work_permit,
                work_start_datetime=start,
                work_end_datetime=end,
                number=extensions_count+1
            )       
        )
        crews = CrewComposition.objects.filter(
            work_permit=work_permit,
            extension=source_extension,
        ).select_related('user')
        crew_data = [{'user': crew.user} for crew in crews]

        another_departments = MemberOfAnotherDepartment.objects.filter(
            work_permit=work_permit,
            extension=source_extension,
        ).select_related('user')
        another_data = [{'user': another.user} for another in another_departments]

        create_crew_compositions_set(work_permit, crew_data, extension)
        create_member_another_department_set(work_permit, another_data, extension)

        return extension

def update_work_permit_extension(work_permit, crew_compositions=None, member_another_departments=None):
    status = WorkPermit.StatusWorkPermit
    with transaction.atomic():
        work_permit = WorkPermit.objects.select_for_update().get(id=work_permit.id)
        if work_permit.status != status.EXTENSION:
            raise StatusWorkPermitError('Ошибка! Статус наряда не соответсвует ожидаемому.')
        try:
            last_ext = Extension.objects.filter(work_permit=work_permit).latest('number')
        except Extension.DoesNotExist as error:
            raise ExtensionConsistencyError(
                'Нарушена целостность данных: не найдено предыдущее продление для наряда.'
            ) from error
        
        
