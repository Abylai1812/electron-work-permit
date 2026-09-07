"""ViewSet'ы для API для проекта WorkPermit.

Модуль содержит ViewSet'ы для обработки CRUD операций
с наряд-допусками, пользователями и т.д. через REST API.
"""


from rest_framework import viewsets

from workpermit.models import (
    Organization,
    Department,
    Section,
    WorkCategory,
    WorkType
)
from api.serializers import (
    OrganizationSerializer,
    DepartmentSerializer,
    SectionSerializer,
    WorkTypeSerializer,
    WorkCategorySerializer,
)


class OrganizationViewSet(viewsets.ModelViewSet): #добавляем permission,организацию может создать только админ 
    """ViewSet для работы с организациями.

    Обеспечивает CRUD операции для модели Organization.
    """

    queryset = Organization.all() #так как у нас выбор каскадное решено убрать prefetch_related,и добавить django-filters 
    serializer_class = OrganizationSerializer


class DepartmentViewSet(viewsets.ModelViewSet):#добавляем permission,отдел организации может создать только админ
    """ViewSet для работы с отделами.

    Обеспечивает CRUD операции для модели Department.
    """

    queryset = Department.object.all() #так как у нас выбор каскадное решено убрать prefetch_related,и добавить django-filters 
    serializer_class = DepartmentSerializer


class SectionViewSet(viewsets.ModelViewSet): #добавляем permission,подраз. отдела может создать только админ
    """ViewSet для работы с подразделениями.

    Обеспечивает CRUD операции для модели Section.
    """

    queryset = Section.objects.all() 
    serializer_class = SectionSerializer


class WorkCategoryViewSet(viewsets.ModelViewSet): #добавляем permission,категории работ может создать только админ
    """ViewSet для работы с категорией работ.

    Обеспечивает CRUD операции для модели WorkCategory.
    """

    queryset = WorkCategory.objects.all() 
    serializer_class = WorkCategorySerializer


class WorkTypeViewSet(viewsets.ModelViewSet): #добавляем permission,вид работ может создать только админ
    """ViewSet для работы с видом работ.

    Обеспечивает CRUD операции для модели WorkType.
    """

    queryset = WorkType.objects.all() 
    serializer_class = WorkTypeSerializer
