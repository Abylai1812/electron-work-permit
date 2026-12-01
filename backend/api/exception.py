"""Для создания пользовательского исключения"""

from rest_framework.exceptions import APIException


class UniqueNumberError(APIException):
    status_code = 409
    default_detail = 'Ошибка! При создании уникального номера.'


class WorkPermitStatusError(APIException):
    status_code = 409
    default_detail = 'Ошибка! Статус наряда не соответсвует ожидаемому.'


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
    

    
    

