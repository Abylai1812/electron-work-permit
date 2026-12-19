"""Для создания пользовательского исключения"""

from rest_framework.exceptions import APIException


class UniqueNumberError(APIException):
    status_code = 409
    default_detail = 'Ошибка! При создании уникального номера.'


class WorkPermitStatusError(APIException):
    status_code = 409
    default_detail = 'Ошибка! Статус наряда не соответсвует ожидаемому.'


class WorkPermitUpdateStatusError(APIException):
    status_code = 409
    default_detail = 'Ошибка! Статус не соответсвует для редактирование наряд-допуска.'


class CrewCompositionError(APIException):
    status_code = 409
    default_detail = 'Данные не подлежат изменению данный момент. Попробуйте позже.'


class SignatureError(APIException):
    status_code = 409
    default_detail = 'Ошибка! При подписании.'


class StatusSignatureError(APIException):
    status_code = 409
    default_detail = 'Ошибка! Статус наряда не соответсвует ожидаемому.'


class StageSignatureError(APIException):
    status_code = 409
    default_detail = 'Ошибка! Этап не соответсвует ожидаемому.'


class DuplicateSignatureError(APIException):
    status_code = 409
    default_detail = 'Ошибка! Уже подписано.'


class TaskAbsentSignatureError(APIException):
    status_code = 404
    default_detail = 'Ошибка! Отсуствует задача или чужая задача.'


class EmptyAirQualityParametersError(APIException):
    status_code = 409
    default_detail = 'Ошибка! Отсуствует показатели анализа воздушной среды.'


class AnalysisAbsentAirError(APIException):
    status_code = 404
    default_detail = 'Ошибка! Отсуствует анализ воздушной среды.'


class LimitExceededExtensionError(APIException):
    status_code = 409
    default_detail = 'Дата продления превышает срок окончания работ, указанный в наряд-допуске.'


class WindowMissedExtensionError(APIException):
    status_code = 409
    default_detail = ('Ошибка! Время начала следующей смены уже наступило или прошло. '
    'Продление невозможно — наряд-допуск необходимо закрыть.')


class ConsistencyExtensionError(APIException):
    status_code = 409
    default_detail = 'Нарушена согласованность данных: не найдено предыдущее продление для наряда.'

   

    
    

