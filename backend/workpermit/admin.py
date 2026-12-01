"""Регистрация моделей в административной панели Django."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserChangeForm, UserCreationForm


from workpermit.models import (
    Organization, Department, Section,
    WorkCategory, WorkType, Position,
    RoleWorkPermit, Employee, CustomUser,
    WorkPermit
)

# Надо полностью написать эту часть 
@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ('name', 'id')
    list_filter = ('name',)


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'organization', 'id')
    list_filter = ('organization',)
    search_fields = ('name', 'organization__name',)
    list_select_related = ('organization',)


@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    list_display = ('name', 'department', 'id')
    list_filter = ('department', 'department__organization')
    search_fields = ('name', 'department__name',) 
    list_select_related = ('department',)


@admin.register(WorkCategory)
class WorkCategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',) 


@admin.register(WorkType)
class WorkTypeAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'work_category',
        'air_analysis_mandatory',
        'fers_mandatory',
        'grs_mandatory',
        'member_another_department_mandatory',
    )
    list_filter = ('work_category',)
    search_fields = ('name', 'work_category__name',)
    list_select_related = ('work_category',)


@admin.register(Position)
class PositionAdmin(admin.ModelAdmin):
    list_display = ('name', 'category')
    list_filter = ('category',)
    search_fields = ('name',)


@admin.register(RoleWorkPermit)
class RoleWorkPermitAdmin(admin.ModelAdmin): 
    list_display = ('name',)
    search_fields = ('name',)
    filter_horizontal = ('position',)# здесь надо подумать есть поле position у который 
    # связь многие ко многим оно правильно


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = (
        'uin',
        'first_name', 
        'last_name',
        'middle_name',
        'phone',
        'section',
        'position',
        )
    list_filter = ('position', 'section__department')
    search_fields = ('uin', 'last_name', 'first_name')
    list_select_related = ('section', 'position')


class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ('uin', 'employee',)


class CustomUserChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = CustomUser
        fields = '__all__'


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    form = CustomUserChangeForm
    add_form = CustomUserCreationForm
    ordering = ('uin',)
    list_display = (
        'id',
        'uin',
        'employee',
        'is_active',
    )
    list_filter = ('is_active',)
    search_fields = (
        'uin',
        'employee__last_name',
        'employee__first_name',
    )
    list_select_related = ('employee',)
    fieldsets = (
        (None, {'fields': ('uin', 'password')}),
        ('Сотрудник', {'fields': ('employee',)}),
        ('Права доступа', 
         {'fields': (
            'is_active', 'is_superuser', 'is_staff', 'groups'
        )}),
        ('Даты', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'uin', 'employee',
                'password1', 'password2'
            ),
        }),
    )


@admin.register(WorkPermit)
class WorkPermitAdmin(admin.ModelAdmin):
    list_display = (
            'id',
            'number', 
            'creator',
            'created_at',
            'status',
            'work_type',
            'organization',
            'department',
            'section',
            'permit_holder',
            'permit_issuer',
            'responsible_manager',
            'permit_approver',
            'work_location',
            'work_location',
            'work_description',
            'work_start_datetime',
            'work_end_datetime',
            'air_analysis_mandatory',
            'fers_mandatory',
            'grs_mandatory',            
            'member_another_department_mandatory',
            'laboratory_technician', 
            'fers_user',
            'grs_user'
        )