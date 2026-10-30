from django.contrib.auth.models import BaseUserManager

class CustomUserManager(BaseUserManager):
    """Менеджер пользователей."""

    def _create_user_with_employee(self, uin, password, employee, **extra_fields):

        from workpermit.models import Employee

        if not uin:
            raise ValueError('ИИН обязателен.')
        if employee is None:
            raise ValueError('Пользователь должен быть привязан к сотруднику.')
        if not isinstance(employee, Employee):
            employee = Employee.objects.get(pk=employee)

        user = self.model(uin=uin, employee=employee, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, uin, password=None, employee=None, **extra_fields):
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)
        return self._create_user_with_employee(
            uin, password, employee, **extra_fields
        )

    def create_superuser(self, uin, password=None, employee=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('У суперпользователя должно быть is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('У суперпользователя должно быть is_superuser=True.')
        return self._create_user_with_employee(
            uin, password, employee, **extra_fields
        )
