"""ViewSet'ы для API для проекта WorkPermit.

Модуль содержит ViewSet'ы для обработки CRUD операций
с наряд-допусками, пользователями и т.д. через REST API.
"""

from django.contrib.auth import get_user_model
from rest_framework import generics, viewsets
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.views import TokenObtainPairView

from workpermit.models import (
    Organization,
    Department,
    Section,
    WorkCategory,
    WorkType,
    Position,
    RoleWorkPermit,
    CustomUser,
)
from api.serializers import (
    OrganizationSerializer,
    DepartmentSerializer,
    SectionSerializer,
    WorkTypeSerializer,
    WorkCategorySerializer,
    PositionSerializer,
    RoleWorkPermitSerializer,
    SignUpSerializer,
    LoginSerializer,
    MeSerializer,
    UserSerializer
)


User = get_user_model()


class OrganizationViewSet(viewsets.ModelViewSet): #добавляем permission,организацию может создать только админ 
    """ViewSet для работы с организациями.

    Обеспечивает CRUD операции для модели Organization.
    """

    queryset = Organization.objects.all() #так как у нас выбор каскадное решено убрать prefetch_related,и добавить django-filters 
    serializer_class = OrganizationSerializer
     # здесь подумать что нужно ordering,filters,pagination,permission и что еще ?


class DepartmentViewSet(viewsets.ModelViewSet):#добавляем permission,отдел организации может создать только админ
    """ViewSet для работы с отделами.

    Обеспечивает CRUD операции для модели Department.
    """

    queryset = Department.objects.all() #так как у нас выбор каскадное решено убрать prefetch_related,и добавить django-filters 
    serializer_class = DepartmentSerializer
     # здесь подумать что нужно ordering,filters,pagination,permission и что еще ?


class SectionViewSet(viewsets.ModelViewSet): #добавляем permission,подраз. отдела может создать только админ
    """ViewSet для работы с подразделениями.

    Обеспечивает CRUD операции для модели Section.
    """

    queryset = Section.objects.all() 
    serializer_class = SectionSerializer
     # здесь подумать что нужно ordering,filters,pagination,permission и что еще ?


class WorkCategoryViewSet(viewsets.ModelViewSet): #добавляем permission,категории работ может создать только админ
    """ViewSet для работы с категорией работ.

    Обеспечивает CRUD операции для модели WorkCategory.
    """

    queryset = WorkCategory.objects.all() 
    serializer_class = WorkCategorySerializer
     # здесь подумать что нужно ordering,filters,pagination,permission и что еще ?


class WorkTypeViewSet(viewsets.ModelViewSet): #добавляем permission,вид работ может создать только админ
    """ViewSet для работы с видом работ.

    Обеспечивает CRUD операции для модели WorkType.
    """

    queryset = WorkType.objects.all() 
    serializer_class = WorkTypeSerializer
     # здесь подумать что нужно ordering,filters,pagination,permission и что еще ?


class PositionViewSet(viewsets.ModelViewSet): #добавляем permission,должности может создать только админ
    """ViewSet для работы с должностями.

    Обеспечивает CRUD операции для модели Position.
    """

    queryset = Position.objects.all() 
    serializer_class = PositionSerializer 
    #здесь надо про Admin/moderator/superuser  
    #здесь подумать что нужно ordering,filters,pagination,permission и что еще ?

class RoleWorkPermitViewSet(viewsets.ModelViewSet): #добавляем permission,должности может создать только админ
    """ViewSet для работы с ролями в наряд-допуске.

    Обеспечивает CRUD операции для модели RoleWorkPermit.
    """

    queryset = RoleWorkPermit.objects.all() 
    serializer_class = RoleWorkPermitSerializer
    #здесь надо про Admin/moderator/superuser 
    #здесь подумать что нужно ordering,filters,pagination,permission и что еще ?


class SignUpView(generics.GenericAPIView):
    """Регистрация пользователя и отправка кода подтверждения на номер телефона."""

    permission_classes = (AllowAny,)
    serializer_class = SignUpSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {'detail': 'Регистрация завершена'},
            status=201,
        )


class LoginView(TokenObtainPairView):
    """Получение JWT-токена."""

    permission_classes = (AllowAny,)
    serializer_class = LoginSerializer


class UserViewSet(viewsets.ReadOnlyModelViewSet):
    """Управление ролями пользователей."""

    queryset = User.objects.all()
    serializer_class = UserSerializer
    # TODO: подумать, оставлять ли все методы (post/delete) доступными,
    # или создание идёт только через SignUp, а вместо delete — блокировка
    #здесь надо про Admin/moderator/superuser 
    #здесь подумать что нужно ordering,filters,pagination,permission и что еще ?

    def get_queryset(self):
        user = self.request.user
        if user.is_admin:
            return User.objects.all()
        return User.objects.filter(id=user.id)
    


class MeView(generics.RetrieveUpdateAPIView):
    """Работа с профилем текущего пользователя."""

    serializer_class = MeSerializer
    #здесь надо про Admin/moderator/superuser 
    #здесь подумать что нужно ordering,filters,pagination,permission и что еще ?

    def get_object(self):
        return self.request.user