"""ViewSet'ы для API для проекта WorkPermit.

Модуль содержит ViewSet'ы для обработки CRUD операций
с наряд-допусками, пользователями и т.д. через REST API.
"""

from django.contrib.auth import get_user_model
from rest_framework import generics, viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.views import TokenObtainPairView

from workpermit.models import (
    Organization,
    Department,
    Section,
    WorkCategory,
    WorkType,
    Position,
    RoleWorkPermit,
    WorkPermit,
    SignedParameters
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
    UserSerializer,
    WorkPermitCreateUpdateSerializer,
    SignedParametersSerializer,
    MyTasksToSignSerializer,
    EnterAirAnalysisSerializer,
    ExtensionSerializer
)
from api.permissions import IsEngineer, IsCreatorOrReadOnly, IsCrewMember
from workpermit.utils.services import (
    create_task_signature,
    sign_task,
    entry_of_analysis_results,
    extend_work_permit,
    update_work_permit_extension
)
from workpermit.errors import (
    StatusWorkPermitError,
    SignatureTaskAbsentError,
    SignatureDuplicateError,
    SignatureStageError,
    SignatureStatusError,
    AirQualityParametersEmptyError,
    AirAnalysisAbsentError,
    ExtensionLimitExceededError,
    ExtensionWindowMissedError,
    ExtensionConsistencyError
)
from api.exception import (
    WorkPermitStatusError,
    StageSignatureError,
    StatusSignatureError,
    DuplicateSignatureError,
    TaskAbsentSignatureError,
    EmptyAirQualityParametersError,
    AnalysisAbsentAirError,
    LimitExceededExtensionError,
    WindowMissedExtensionError,
    ConsistencyExtensionError
)


User = get_user_model()


class OrganizationViewSet(viewsets.ReadOnlyModelViewSet): #добавляем permission,организацию может создать только админ 
    """ViewSet для работы с организациями.

    Обеспечивает CRUD операции для модели Organization.
    """

    queryset = Organization.objects.all() #так как у нас выбор каскадное решено убрать prefetch_related,и добавить django-filters 
    serializer_class = OrganizationSerializer
     # здесь подумать что нужно ordering,filters,pagination,permission и что еще ?


class DepartmentViewSet(viewsets.ReadOnlyModelViewSet):#добавляем permission,отдел организации может создать только админ
    """ViewSet для работы с отделами.

    Обеспечивает CRUD операции для модели Department.
    """

    queryset = Department.objects.all() #так как у нас выбор каскадное решено убрать prefetch_related,и добавить django-filters 
    serializer_class = DepartmentSerializer
     # здесь подумать что нужно ordering,filters,pagination,permission и что еще ?


class SectionViewSet(viewsets.ReadOnlyModelViewSet): #добавляем permission,подраз. отдела может создать только админ
    """ViewSet для работы с подразделениями.

    Обеспечивает CRUD операции для модели Section.
    """

    queryset = Section.objects.all() 
    serializer_class = SectionSerializer
     # здесь подумать что нужно ordering,filters,pagination,permission и что еще ?


class WorkCategoryViewSet(viewsets.ReadOnlyModelViewSet): #добавляем permission,категории работ может создать только админ
    """ViewSet для работы с категорией работ.

    Обеспечивает CRUD операции для модели WorkCategory.
    """

    queryset = WorkCategory.objects.all() 
    serializer_class = WorkCategorySerializer
     # здесь подумать что нужно ordering,filters,pagination,permission и что еще ?


class WorkTypeViewSet(viewsets.ReadOnlyModelViewSet): #добавляем permission,вид работ может создать только админ
    """ViewSet для работы с видом работ.

    Обеспечивает CRUD операции для модели WorkType.
    """

    queryset = WorkType.objects.all() 
    serializer_class = WorkTypeSerializer
     # здесь подумать что нужно ordering,filters,pagination,permission и что еще ?


class PositionViewSet(viewsets.ReadOnlyModelViewSet): #добавляем permission,должности может создать только админ
    """ViewSet для работы с должностями.

    Обеспечивает CRUD операции для модели Position.
    """

    queryset = Position.objects.all() 
    serializer_class = PositionSerializer 
    #здесь надо про Admin/moderator/superuser  
    #здесь подумать что нужно ordering,filters,pagination,permission и что еще ?

class RoleWorkPermitViewSet(viewsets.ReadOnlyModelViewSet): #добавляем permission,должности может создать только админ
    """ViewSet для работы с ролями в наряд-допуске.

    Обеспечивает CRUD операции для модели RoleWorkPermit.
    """

    queryset = RoleWorkPermit.objects.all() 
    serializer_class = RoleWorkPermitSerializer
    #здесь надо про Admin/moderator/superuser 
    #здесь подумать что нужно ordering,filters,pagination,permission и что еще ?


class SignUpView(generics.GenericAPIView):
    """Регистрация пользователя."""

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
        # if user.is_admin:
        #     return User.objects.all()
        return User.objects.filter(id=user.id)
    


class MeView(generics.RetrieveUpdateAPIView):
    """Работа с профилем текущего пользователя."""

    serializer_class = MeSerializer
    #здесь надо про Admin/moderator/superuser 
    #здесь подумать что нужно ordering,filters,pagination,permission и что еще ?

    def get_object(self):
        return self.request.user


class WorkPermitViewSet(viewsets.ModelViewSet):
    """ViewSet для работы с нарядам-допуска.

    Обеспечивает CRUD операции для модели WorkPermit.
    """
    queryset = WorkPermit.objects.all().order_by('-created_at')
    serializer_class = WorkPermitCreateUpdateSerializer
    permission_classes = (IsAuthenticated,) #временное решение
    http_method_names = ('get', 'post', 'patch', 'head', 'options')

    def perform_create(self, serializer):
        """Автоматически назначает создателем наряда текущего пользователя."""
        serializer.save(creator=self.request.user)

    # def get_permissions(self):
    #     if self.action in ('list', 'create'):
    #         permission_classes = (IsEngineer,)
    #     elif self.action in ('retrieve',):
    #         permission_classes = (IsCrewMember | IsEngineer,)
    #     elif self.action in ('partial_update',):
    #         permission_classes = (IsCreatorOrReadOnly,)
    #     else:
    #         permission_classes = (IsA)
    #     return [permission() for permission in permission_classes]

    @action(
        detail=True,
        methods=['post'],
        serializer_class=SignedParametersSerializer,
        permission_classes=(IsAuthenticated,), # временное решение здесь нужен другое
        url_path='send_approval'
    )
    def send_for_approval(self, request, pk=None):
        work_permit = self.get_object()
        try:
            tasks = create_task_signature(work_permit)
        except StatusWorkPermitError as error:
            raise WorkPermitStatusError() from error
        serializer = self.get_serializer(tasks, many=True) 
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(
        detail=True,
        methods=['post'],
        permission_classes=(IsAuthenticated,),# временное решение здесь нужен другое
        url_path=r'tasks/(?P<task_id>\d+)/sign'
    )
    def sign_the_task(self, request, pk=None, task_id=None):
        work_permit = self.get_object()
        try:
            sign_task(work_permit=work_permit, user=request.user, task_id=task_id)
        except SignatureTaskAbsentError as error:
            raise TaskAbsentSignatureError() from error
        except SignatureStatusError as error:
            raise StatusSignatureError() from error
        except SignatureStageError as error:
            raise StageSignatureError() from error
        except SignatureDuplicateError as error:
            raise DuplicateSignatureError() from error
        except AirQualityParametersEmptyError as error:
            raise EmptyAirQualityParametersError() from error
        return Response(status=status.HTTP_201_CREATED)

    @action(
        detail=False, 
        methods=['get'],
        serializer_class=MyTasksToSignSerializer,
        permission_classes=(IsAuthenticated,),
        url_path='my_tasks'
    )
    def my_tasks_list(self, request):
        tasks = ( 
            SignedParameters.objects
                .filter(
                    user=request.user,
                    signature__isnull=True,
                    work_permit__status=WorkPermit.StatusWorkPermit.APPROVAL
                )
                .order_by('id')
            )
        serializer = self.get_serializer(tasks, many=True)
        return Response(serializer.data)

    @action(
        detail=True,
        methods=['post'],
        serializer_class=EnterAirAnalysisSerializer,
        permission_classes=(IsAuthenticated,),# временное решение здесь нужен другое
        url_path='analysis'
    )
    def enter_of_the_analysis_results(self, request, pk=None):
        work_permit = self.get_object()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        air_quality_parameters = serializer.validated_data['air_quality_parameters']
        try:
            entry_of_analysis_results(
                work_permit=work_permit,
                user=request.user,
                air_quality_parameters=air_quality_parameters
            )
        except AirAnalysisAbsentError as error:
            raise AnalysisAbsentAirError() from error
        except SignatureTaskAbsentError as error:
            raise TaskAbsentSignatureError() from error
        except SignatureStatusError as error:
            raise StatusSignatureError() from error
        except SignatureStageError as error:
            raise StageSignatureError() from error
        except SignatureDuplicateError as error:
            raise DuplicateSignatureError() from error
        return Response(status=status.HTTP_201_CREATED)

    @action(
        detail=True,
        methods=['post'],
        serializer_class=ExtensionSerializer,
        permission_classes=(IsAuthenticated,),# временное решение здесь нужен другое
        url_path='extension'
    )
    def extend_the_work_permit(self, request, pk=None):
        work_permit = self.get_object()
        try:
            extensions = extend_work_permit(work_permit=work_permit)
        except ExtensionLimitExceededError as error:
            raise LimitExceededExtensionError() from error
        except ExtensionWindowMissedError as error:
            raise WindowMissedExtensionError() from error
        except StatusWorkPermitError as error:
            raise WorkPermitStatusError() from error
        serializer = self.get_serializer(extensions)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    
    @extend_the_work_permit.mapping.patch
    def update_the_work_permit_extension(self, request, pk=None):
        work_permit = self.get_object()
        serializer = self.get_serializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        try:
            update_work_permit_extension(work_permit)
        except ExtensionConsistencyError as error:
            raise ConsistencyExtensionError from error
        except StatusWorkPermitError as error:
            raise WorkPermitStatusError() from error

        


        
