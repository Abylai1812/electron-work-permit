"""Для создания пользовательского исключения"""

from rest_framework.exceptions import APIException


class UniqueNumberError(APIException):
    status_code = 503
    default_detail = 'Ошибка! При создании уникального номера.'
