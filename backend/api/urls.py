"""URL-маршруты для API проекта WorkPermit.

Определяет endpoints для работы с нарядами-допуска, пользователями и т.д.
"""


from django.urls import include, path
from rest_framework.routers import DefaultRouter

from api.views import (
    OrganizationViewSet,
    DepartmentViewSet,
    SectionViewSet,
    WorkCategoryViewSet,
    WorkTypeViewSet,
)


router = DefaultRouter()
router.register(r'organization', OrganizationViewSet, basename='organization')
router.register(r'department', DepartmentViewSet, basename='department')
router.register(r'section', SectionViewSet, basename='section')
router.register(r'workcategory', WorkCategoryViewSet, basename='workcategory')
router.register(r'worktype', WorkTypeViewSet, basename='worktype')


urlpatterns = [
    path('', include(router.urls)),
]