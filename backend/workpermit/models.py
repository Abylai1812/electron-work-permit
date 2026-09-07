"""Модели для приложения workpermit.

Содержит все необходимые модели для электронного оформление наряд-допуска.
"""

from django.contrib.auth.models import AbstractUser
from django.db import models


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
    air_analysis_mandatory = models.BooleanField(default=False)
    fers_mandatory = models.BooleanField(default=False)
    grs_mandatory = models.BooleanField(default=False)
    another_department_mandatory = models.BooleanField(default=False)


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
        ETS = 'engineering and technical staff', 'инженерно-технический работник'
        WORKER = 'worker', 'Рабочий'

    name = models.CharField('Название', max_length=256)
    category = models.CharField(
        'Категория',
        max_length=256,
        choices=CategoryPosition.choices,
        default=CategoryPosition.WORKER,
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
        through='RoleAssignment',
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


class RoleAssignment(models.Model):
    """Модель для связи Должности и Роль в наряд-допуске."""

    position = models.ForeignKey(
        Position,
        on_delete=models.PROTECT,
        related_name='role_assignments',
        verbose_name='Должность'
    )
    role_work_permit = models.ForeignKey(
        RoleWorkPermit,
        on_delete=models.PROTECT,
        related_name='role_assignments',
        verbose_name='Роль в наряд-допуске'
    )

    class Meta:
        """Мета-класс для настройки модели RoleAssignment."""

        verbose_name = 'Назначение роль в наряд-допуске'
        verbose_name_plural = 'Назначение ролей в наряд-допуске'

    def __str__(self):
        """Возвращает строковое представление назначение роль в наряд-допуске."""
        return f'{self.position} {self.role_work_permit}'


class User(AbstractUser):
    """Модель Пользователей унаследован от AbstractUser."""

    USERNAME_FIELD = 'uin'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    username = None
    email = None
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
        related_name='users',
        verbose_name='Подразделение'
    )
    position = models.ForeignKey(
        Position,
        on_delete=models.PROTECT,
        related_name='users',
        verbose_name='Должность'
    )

    class Meta(AbstractUser.Meta):
        """Мета-класс для настройки модели User."""

        ordering = ('last_name',)
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        """Возвращает строковое представление ФИО пользователя."""
        return f'{self.last_name} {self.first_name}'


class WorkPermit(models.Model):
    """Модель Наряд-допуска."""

    number = models.CharField(
        max_length=50, 
        unique=True, 
        verbose_name="Номер наряда"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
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
    organization = models.ForeignKey(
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
        User,
        on_delete=models.PROTECT,
        related_name='held_work_permits',
        verbose_name='Производитель работ'
    )
    permit_issuer = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='issued_work_permits',
        verbose_name='Допускающий к работе'
    )
    responsible_manager = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='managed_work_permits',
        verbose_name='Ответственный руководитель'
    )
    permit_approver = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='approved_permits',
        verbose_name='Утверждающее лицо'
    )
    work_location = models.TextField('Место работы')
    work_description = models.TextField('Описание работы')
    work_start_datetime = models.DateTimeField() # валидация надо
    work_end_datetime = models.DateTimeField() # валидация надо


    class Meta:
        """Мета-класс для настройки модели WorkPermit."""

        verbose_name = 'Наряд-допуск.'
        verbose_name_plural = 'Наряд-допуски.'

    def __str__(self):
        """Возвращает строковое представление номер наряд-допуска."""
        return self.number


class CrewComposition(models.Model):
    """Модель состав членов рабочий бригады."""

    work_permit = models.ForeignKey(
        WorkPermit,
        on_delete=models.PROTECT,
        related_name='crew_compositions',
        verbose_name='Наряд-допуск'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='crew_compositions',
        verbose_name='Пользователь'
    )
    last_name = models.CharField('Фамилия', max_length=150, blank=False)
    first_name = models.CharField('Имя', max_length=150, blank=False)
    middle_name = models.CharField('Отчества', max_length=150, blank=True)
    organization = models.CharField('Организация', max_length=256)
    department = models.CharField('Отдел(филиал)', max_length=256)
    section =  models.CharField('Подразделение', max_length=256)
    position = models.CharField('Должность', max_length=256, blank=False)
    signed_at = models.DateTimeField(blank=True, null=True, verbose_name="Дата/время ознакомления")

    class Meta:
        """Мета-класс для настройки модели CrewComposition."""

        verbose_name = 'Состав рабочий бригады.'
        verbose_name_plural = 'Составы рабочий бригады.'

    def __str__(self):
        """Возвращает строковое представление состав рабочий бригады."""
        return f'{self.last_name} {self.first_name} {self.position}'


class AirAnalysis(models.Model):
    """Модель анализ воздушной среды."""

    work_permit = models.ForeignKey(
        WorkPermit,
        on_delete=models.PROTECT,
        related_name='air_analyses',
        verbose_name='Наряд-допуск'
    )
    laboratory_technician  = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='air_analyses',
        verbose_name='Инженер-лаборант'
    )
    air_quality_monitor = models.CharField('Оборудование', max_length=150, blank=False)
    signed_at = models.DateTimeField(blank=True, null=True, verbose_name="Дата/время подписи")

    class Meta:
        """Мета-класс для настройки модели AirAnalysis."""

        verbose_name = 'Анализ воздушной среды.'
        verbose_name_plural = 'Анализы воздушной среды.'

    # def __str__(self):
    #     """Возвращает строковое представление анализ воздушной среды."""
    #     return #пока не знаю что он должен вернуть или не надо здесь ?


class AirQualityParameters(models.Model):
    """Модель показатель анализа воздушной среды."""

    air_analysis = models.ForeignKey(
        AirAnalysis,
        on_delete=models.PROTECT,
        related_name='air_quality_parameters',
        verbose_name='Анализ воздушной среды'
    )
    name = models.CharField('Название', max_length=256)
    airborne_concentration = models.FloatField('Концентрация вещества')
    measurement_unit = models.CharField('Единица измерения', max_length=64)

    class Meta:
        """Мета-класс для настройки модели AirQualityParameters."""

        verbose_name = 'Показатель анализа воздушной среды.'
        verbose_name_plural = 'Показатели анализа воздушной среды.'

    def __str__(self):
        """Возвращает строковое представление показатели анализа воздушной среды."""
        return self.name


