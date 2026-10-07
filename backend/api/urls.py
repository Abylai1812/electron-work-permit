"""URL-маршруты для API проекта WorkPermit.

Определяет endpoints для работы с нарядами-допуска, пользователями и т.д.
"""


from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView, TokenBlacklistView

from api.views import (
    OrganizationViewSet,
    DepartmentViewSet,
    SectionViewSet,
    WorkCategoryViewSet,
    WorkTypeViewSet,
    PositionViewSet,
    RoleWorkPermitViewSet,
    SignUpView,
    UserViewSet,
    LoginView,
    MeView,
    WorkPermitViewSet
)


router = DefaultRouter()
router.register(r'users', UserViewSet, basename='users')
router.register(r'organization', OrganizationViewSet, basename='organization')
router.register(r'department', DepartmentViewSet, basename='department')
router.register(r'section', SectionViewSet, basename='section')
router.register(r'workcategory', WorkCategoryViewSet, basename='workcategory')
router.register(r'worktype', WorkTypeViewSet, basename='worktype')
router.register(r'position', PositionViewSet, basename='position')
router.register(r'roleworkpermit', RoleWorkPermitViewSet, basename='roleworkpermit')
router.register(r'workpermit', WorkPermitViewSet, basename='workpermit')

urlpatterns = [
    path('users/me/', MeView.as_view(), name='me'),
    path('', include(router.urls)),
    path('auth/signup/', SignUpView.as_view(), name='signup'),
    path('auth/login/', LoginView.as_view(), name='login'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/logout/', TokenBlacklistView.as_view(), name='token_blacklist'),
]