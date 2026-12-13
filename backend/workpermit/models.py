"""Модели для приложения workpermit.

Содержит все необходимые модели для электронного оформление наряд-допуска.
"""

from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q

from workpermit.managers import CustomUserManager


# UniqueConstraint в CustomUser.Meta - посмотреть все классы и переписать где оно нужно

class Organization(models.Model):
    """Модель организации(компания)."""

    name = models.CharField('Название', max_length=256)

    class Meta:
        """Мета-класс для настройки модели Organization."""

        verbose_name = 'Организация'
        verbose_name_plural = 'Организации'

    def __str__(self):
        """Возвращает строковое представление организации."""
        return self.name


class Department(models.Model):
    """Модель отдел(филиал) у организации."""

    name = models.CharField('Название', max_length=256)
    organization = models.ForeignKey(
        Organization,
        on_delete=models.PROTECT,
        related_name='departments',
        verbose_name='Организация'
    )

    class Meta:
        """Мета-класс для настройки модели Department."""

        verbose_name = 'Отдел(филиал)'
        verbose_name_plural = 'Отделы(филиалы)'

    def __str__(self):
        """Возвращает строковое представление отдела(филиала)."""
        return self.name


class Section(models.Model):
    """Модель подразделение у отдела."""

    name = models.CharField('Название', max_length=256)
    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        related_name='sections',
        verbose_name='Отдел(филиал)'
    )

    class Meta:
        """Мета-класс для настройки модели Section."""

        verbose_name = 'Подразделение'
        verbose_name_plural = 'Подразделения'

    def __str__(self):
        """Возвращает строковое представление подразделение."""
        return self.name


class WorkCategory(models.Model):
    """Модель категория работы."""

    name = models.CharField('Название', max_length=256)

    class Meta:
        """Мета-класс для настройки модели WorkCategory."""

        verbose_name = 'Категория работ'
        verbose_name_plural = 'Категория работы'

    def __str__(self):
        """Возвращает строковое представление категории работы."""
        return self.name


class WorkType(models.Model):
    """Модель вид работы у категории работы."""

    name = models.CharField('Название', max_length=256)
    work_category = models.ForeignKey(
        WorkCategory,
        on_delete=models.PROTECT,
        related_name='work_types',
        verbose_name='Категория работы'
    )
    air_analysis_mandatory = models.BooleanField('Анализ воздушной среды', default=False)
    fers_mandatory = models.BooleanField('ПАСЧ', default=False)
    grs_mandatory = models.BooleanField('ГСС', default=False)
    member_another_department_mandatory = models.BooleanField('Член других отделов', default=False)

    class Meta:
        """Мета-класс для настройки модели WorkType."""

        verbose_name = 'Вид работ'
        verbose_name_plural = 'Вид работы'

    def __str__(self):
        """Возвращает строковое представление вид работы."""
        return self.name


class Position(models.Model):
    """Модель должность у пользователя."""

    class CategoryPosition(models.TextChoices):
        ETS = 'ets', 'Инженерно-технический работник'
        WORKER = 'worker', 'Рабочий'

    name = models.CharField('Название', max_length=256, unique=True)
    category = models.CharField(
        'Категория',
        max_length=256,
        choices=CategoryPosition.choices,
    )

    class Meta:
        """Мета-класс для настройки модели Position."""

        verbose_name = 'Должность'
        verbose_name_plural = 'Должности'

    def __str__(self):
        """Возвращает строковое представление должности."""
        return f'{self.name} {self.category}'


class RoleWorkPermit(models.Model):
    """Модель роль в наряд-допуске."""

    name = models.CharField('Название', max_length=256)
    position = models.ManyToManyField(
        Position,
        related_name='role_work_permits',
        verbose_name='Должность'
    )

    class Meta:
        """Мета-класс для настройки модели RoleWorkPermit."""

        verbose_name = 'Роль в наряд-допуске'
        verbose_name_plural = 'Роли в наряд-допуске'

    def __str__(self):
        """Возвращает строковое представление роль в наряд-допуске."""
        return self.name


class Employee(models.Model):
    """Модель справочник сотрудников."""

    uin = models.CharField(
        'ИИН',
        max_length=12,
        unique=True, #здесь добавим позже валидаторы
    )
    last_name = models.CharField('Фамилия', max_length=150, blank=False)
    first_name = models.CharField('Имя', max_length=150, blank=False)
    middle_name = models.CharField('Отчества', max_length=150, blank=True)
    phone = models.CharField('Номер телефона', max_length=10) #здесь добавим позже валидаторы
    section = models.ForeignKey(
        Section,
        on_delete=models.PROTECT,
        related_name='employees',
        verbose_name='Подразделение'
    )
    position = models.ForeignKey(
        Position,
        on_delete=models.PROTECT,
        related_name='employees',
        verbose_name='Должность'
    )
    is_active = models.BooleanField('Работает', default=True) # на будущее проверка что работник не уволился
    
    class Meta:
        """Мета-класс для настройки модели Employee."""

        verbose_name = 'Сотрудник'
        verbose_name_plural = 'Сотрудники'

    def __str__(self):
        """Возвращает строковое представление сотрудников."""
        return f'{self.last_name} {self.first_name} ({self.uin})'


class CustomUser(AbstractUser):
    """Модель Пользователей унаследован от AbstractUser."""

    USERNAME_FIELD = 'uin'
    REQUIRED_FIELDS = ['employee']
    objects = CustomUserManager()

    username = None
    email = None
    first_name = None
    last_name = None
    uin = models.CharField(
        'ИИН',
        max_length=12,
        unique=True, #здесь добавим позже валидаторы
    )
    employee = models.OneToOneField(
        Employee,
        on_delete=models.PROTECT,
        related_name='user_account',
        verbose_name='Сотрудник',
    )

    class Meta(AbstractUser.Meta):
        """Мета-класс для настройки модели User."""

        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
        constraints = [
            models.UniqueConstraint(
                fields=['uin'],
                name='unique_uin'
            )
        ]

    def get_full_name(self):
        return f'{self.employee.last_name} {self.employee.first_name}'.strip()

    def get_short_name(self):
        return self.employee.first_name

    def __str__(self):
        """Возвращает строковое представление ФИО пользователя."""
        return f'{self.employee.last_name} {self.employee.first_name}'


class WorkPermit(models.Model):
    """Модель Наряд-допуска."""

    class StatusWorkPermit(models.TextChoices):
        DRAFT = 'draft', 'Черновик'
        APPROVAL = 'approval', 'Согласование'
        ACTIVE = 'active', 'Активный'
        AWAITING_CONFIRMATION = 'awaiting_confirmation', 'Ждет подтверждение'
        EXTENSION = 'extension', 'Продление'
        CLOSED = 'closed', 'Закрыт'

    number = models.CharField(
        max_length=50, 
        unique=True, 
        verbose_name="Номер наряда"
    )
    creator = models.ForeignKey(
        CustomUser,
        on_delete=models.PROTECT,
        related_name='work_permits',
        verbose_name='Создатель наряд-допуска'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    status = models.CharField(
        max_length=30, choices=StatusWorkPermit.choices, default=StatusWorkPermit.DRAFT
    )
    work_type = models.ForeignKey(
        WorkType,
        on_delete=models.PROTECT,
        related_name='work_permits',
        verbose_name='Вид работы'
    )
    organization = models.ForeignKey(
        Organization,
        on_delete=models.PROTECT,
        related_name='work_permits',
        verbose_name='Организация'
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        related_name='work_permits',
        verbose_name='Отдел'
    )
    section = models.ForeignKey(
        Section,
        on_delete=models.PROTECT,
        related_name='work_permits',
        verbose_name='Подразделение'
    )
    permit_holder = models.ForeignKey(
        CustomUser,
        on_delete=models.PROTECT,
        related_name='held_work_permits',
        verbose_name='Производитель работ'
    )
    permit_issuer = models.ForeignKey(
        CustomUser,
        on_delete=models.PROTECT,
        related_name='issued_work_permits',
        verbose_name='Допускающий к работе'
    )
    responsible_manager = models.ForeignKey(
        CustomUser,
        on_delete=models.PROTECT,
        related_name='managed_work_permits',
        verbose_name='Ответственный руководитель'
    )
    permit_approver = models.ForeignKey(
        CustomUser,
        on_delete=models.PROTECT,
        related_name='approved_permits',
        verbose_name='Инженер ТБ'
    )
    work_location = models.TextField('Место работы')
    work_description = models.TextField('Описание работы')
    work_start_datetime = models.DateTimeField() # валидация надо
    work_end_datetime = models.DateTimeField() # валидация надо
    air_analysis_mandatory = models.BooleanField('Анализ воздушной среды', default=False)
    fers_mandatory = models.BooleanField('ПАСЧ', default=False)
    grs_mandatory = models.BooleanField('ГСС', default=False)
    member_another_department_mandatory = models.BooleanField('Член других отделов', default=False)

    laboratory_technician = models.ForeignKey(
        CustomUser,
        on_delete=models.PROTECT,
        related_name='laboratory_work_permits',
        verbose_name='Инженер-лаборант',
        blank=True,
        null=True
    )
    fers_user = models.ForeignKey(
        CustomUser,
        on_delete=models.PROTECT,
        related_name='fers_work_permits',
        verbose_name='ПАСЧ',
        blank=True,
        null=True
    )
    grs_user = models.ForeignKey(
        CustomUser,
        on_delete=models.PROTECT,
        related_name='grs_work_permits',
        verbose_name='ГСС',
        blank=True,
        null=True
    )

    class Meta:
        """Мета-класс для настройки модели WorkPermit."""

        verbose_name = 'Наряд-допуск.'
        verbose_name_plural = 'Наряд-допуск'

    def __str__(self):
        """Возвращает строковое представление номер наряд-допуска."""
        return self.number


class Extension(models.Model):
    """Модель продление наряд-допуска."""

    work_permit = models.ForeignKey(
        WorkPermit,
        on_delete=models.PROTECT,
        related_name='extensions',
        verbose_name='Продление наряд-допуска',
    )
    laboratory_technician = models.ForeignKey(
        CustomUser,
        on_delete=models.PROTECT,
        related_name='laboratory_technician_extensions',
        verbose_name='Инженер-лаборант на продлении',
        blank=True,
        null=True
    )
    number = models.PositiveIntegerField( 
        verbose_name="Номер продление"
    )
    work_start_datetime = models.DateTimeField() 
    work_end_datetime = models.DateTimeField()

    class Meta:
        """Мета-класс для настройки модели Extension."""

        verbose_name = 'Продление.'
        verbose_name_plural = 'Продлении.'
        constraints = [
            models.UniqueConstraint(
                fields=['work_permit', 'number',],
                name='unique_permit_number'
            ),
            models.UniqueConstraint(
                fields=['work_permit', 'work_start_datetime'],
                name='unique_permit_start_datetime'
            )
        ]


class BaseCrewMember(models.Model):
    """Общепринятая модель состав членов рабочий бригады и других организаций."""

    last_name = models.CharField('Фамилия', max_length=150, blank=False)
    first_name = models.CharField('Имя', max_length=150, blank=False)
    middle_name = models.CharField('Отчества', max_length=150, blank=True)
    organization = models.CharField('Организация', max_length=256)
    department = models.CharField('Отдел(филиал)', max_length=256)
    section =  models.CharField('Подразделение', max_length=256)
    position = models.CharField('Должность', max_length=256, blank=False)

    class Meta:
        """Мета-класс для настройки модели BaseCrewMember."""

        abstract = True  
        verbose_name = 'Состав рабочий бригады и член других организаций.'
        verbose_name_plural = 'Составы рабочий бригады и члены других организаций.'

    def __str__(self):
        """Возвращает строковое представление член состава."""
        return f'{self.last_name} {self.first_name} {self.position}'


class CrewComposition(BaseCrewMember):
    """Модель состав членов рабочий бригады."""

    work_permit = models.ForeignKey(
        WorkPermit,
        on_delete=models.PROTECT,
        related_name='crew_compositions',
        verbose_name='Наряд-допуск'
    )
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.PROTECT,
        related_name='crew_compositions',
        verbose_name='Пользователь'
    )
    extension = models.ForeignKey(
        Extension,
        on_delete=models.PROTECT,
        related_name='crew_compositions',
        verbose_name='Продление',
        null=True,
        blank=True
    )

    class Meta:
        """Мета-класс для настройки модели CrewComposition."""

        verbose_name = 'Состав рабочий бригады.'
        verbose_name_plural = 'Составы рабочий бригады.'
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'work_permit'],
                condition=Q(extension__isnull=True),
                name='unique_user_work_permit'
            ),
            models.UniqueConstraint(
                fields=['extension', 'user'],
                condition=Q(extension__isnull=False),
                name='unique_user_crew_extension'
            )
        ]
        

class MemberOfAnotherDepartment(BaseCrewMember):
    """Составы других организации."""

    work_permit = models.ForeignKey(
        WorkPermit,
        on_delete=models.PROTECT,
        related_name='member_another_departments',
        verbose_name='Наряд-допуск'
    )
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.PROTECT,
        related_name='member_another_departments',
        verbose_name='Пользователь'
    )
    extension = models.ForeignKey(
        Extension,
        on_delete=models.PROTECT,
        related_name='member_another_departments',
        verbose_name='Продление',
        null=True,
        blank=True
    )

    class Meta:
        """Мета-класс для настройки модели MemberOfAnotherDepartment."""

        verbose_name = 'Член другого отдела.'
        verbose_name_plural = 'Члены другого отдела.'
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'work_permit'],
                condition=Q(extension__isnull=True),
                name='unique_another_user_work_permit'
            ),
            models.UniqueConstraint(
                fields=['extension', 'user'],
                condition=Q(extension__isnull=False),
                name='unique_user_another_extension'
            )
        ]


class AirAnalysis(models.Model):
    """Модель анализ воздушной среды."""

    work_permit = models.ForeignKey(
        WorkPermit,
        on_delete=models.PROTECT,
        related_name='air_analyses',
        verbose_name='Наряд-допуск'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    extension = models.ForeignKey(
        Extension,
        on_delete=models.PROTECT,
        related_name='air_analysis',
        verbose_name='Продление',
        null=True,
        blank=True
    )

    class Meta:
        """Мета-класс для настройки модели AirAnalysis."""

        verbose_name = 'Анализ воздушной среды.'
        verbose_name_plural = 'Анализы воздушной среды.'

    # def __str__(self):
    #     """Возвращает строковое представление анализ воздушной среды."""
    #     return #пока не знаю что он должен вернуть или не надо здесь ?
        constraints = [
            models.UniqueConstraint(
                fields=['work_permit',],
                condition=Q(extension__isnull=True),
                name='unique_permit'
            ),
            models.UniqueConstraint(
                fields=['extension'],
                condition=Q(extension__isnull=False),
                name='unique_extension'
            )
        ]


class AirQualityParameters(models.Model):
    """Модель показатель анализа воздушной среды."""

    air_analysis = models.ForeignKey(
        AirAnalysis,
        on_delete=models.PROTECT,
        related_name='air_quality_parameters',
        verbose_name='Анализ воздушной среды'
    )
    air_quality_monitor = models.CharField('Оборудование', max_length=150, blank=False)
    name = models.CharField('Название', max_length=256)
    permissible_concentration = models.FloatField(
        'Допустимая концентрация вещества',
        validators=[MinValueValidator(0.0, message='Допустимая концентрация вещества не может быть отрицательной')]
    )
    airborne_concentration = models.FloatField(
        'Концентрация вещества',
        validators=[MinValueValidator(0.0, message='Концентрация вещества не может быть отрицательной')]
    )
    measurement_unit = models.CharField('Единица измерения', max_length=64)

    class Meta:
        """Мета-класс для настройки модели AirQualityParameters."""

        verbose_name = 'Показатель анализа воздушной среды.'
        verbose_name_plural = 'Показатели анализа воздушной среды.'

    def __str__(self):
        """Возвращает строковое представление показатели анализа воздушной среды."""
        return self.name


class SignedParameters(models.Model):
    """Модель параметры подписи."""

    class Role(models.TextChoices):
        PERMIT_HOLDER = 'permit_holder', 'Производитель работ'
        PERMIT_ISSUER = 'permit_issuer', 'Допускающий'
        RESPONSIBLE_MANAGER = 'responsible_manager', 'Ответственный руководитель'
        PERMIT_APPROVER = 'permit_approver', 'Инженер ТБ'
        CREW_MEMBER = 'crew_member', 'Член бригады'
        LABORATORY_TECHNICIAN = 'laboratory_technician', 'Лаборант анализ воздушной среды'
        FERS = 'fers', 'ПАСЧ'
        GRS = 'grs', 'ГСС'
        MEMBER_ANOTHER_DEPARTMENTS = 'member_another_departments', 'Член других отделов'

    class Stage(models.TextChoices):
        APPROVAL = 'approval', 'Согласование'
        EXTENSION = 'extension', 'Продление'
        CLOSING = 'closing', 'Закрытие' 

    work_permit = models.ForeignKey(
        WorkPermit,
        on_delete=models.PROTECT,
        related_name= 'signed_parameters',
        verbose_name='Наряд-допуск'
    )
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.PROTECT,
        related_name='signed_parameters',
        verbose_name='Пользователь'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    role = models.CharField(
        'Роль в наряд-допуске',
        max_length=256,
        choices=Role.choices,
    )
    stage =  models.CharField(
        'Этап наряд-допуска',
        max_length=256,
        choices=Stage.choices,
    )
    extension = models.ForeignKey(
        Extension,
        on_delete=models.PROTECT,
        related_name='signed_parameters',
        verbose_name='Продление',
        null=True,
        blank=True
    )

    class Meta:
        """Мета-класс для настройки модели SignedParameters."""

        verbose_name = 'Параметр подписи.'
        verbose_name_plural = 'Параметры подписи.'
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'work_permit', 'role', 'stage'],
                condition=Q(extension__isnull=True),
                name='unique_user_permit_role'
            ),
            models.UniqueConstraint(
                fields=['extension', 'user', 'role'],
                condition=Q(extension__isnull=False),
                name='unique_user_extension'
            ),
            models.CheckConstraint(
                check=(
                    Q(stage='extension', extension__isnull=False)
                    | ~Q(stage='extension') & Q(extension__isnull=True)
                ),
                name='check_stage_extension_consistency'
            )
        ]


class Signature(models.Model):
    """Модель подписи."""

    # signature = в будущем здесь будет файл с ЭЦП подписью
    signed_parameters = models.OneToOneField(
        SignedParameters,
        on_delete=models.PROTECT,
        related_name='signature',
        verbose_name='Параметры подписи',
    )
    completed_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата выполнения")

    class Meta:
        """Мета-класс для настройки модели SignedParameters."""

        verbose_name = 'Подпись'
        verbose_name_plural = 'Подписи'
    

