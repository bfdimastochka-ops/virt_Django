from django.db import models


class Role(models.Model):
    ADMIN = 'admin'
    USER = 'user'
    ROLE_CHOICES = [
        (ADMIN, 'Admin'),
        (USER, 'User'),
    ]

    name = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        unique=True,
        verbose_name='Назва ролі',
    )
    description = models.TextField(blank=True, verbose_name='Опис')

    class Meta:
        verbose_name = 'Роль'
        verbose_name_plural = 'Ролі'

    def __str__(self) -> str:
        return self.get_name_display()


class Group(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name='Назва групи')
    description = models.TextField(blank=True, verbose_name='Опис')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Створено')

    class Meta:
        verbose_name = 'Група'
        verbose_name_plural = 'Групи'

    def __str__(self) -> str:
        return self.name


class User(models.Model):
    name = models.CharField(max_length=150, verbose_name="Ім'я")
    email = models.EmailField(unique=True, verbose_name='Електронна пошта')
    role = models.ForeignKey(
        Role,
        on_delete=models.PROTECT,
        related_name='users',
        verbose_name='Роль',
    )
    groups = models.ManyToManyField(
        Group,
        related_name='members',
        blank=True,
        verbose_name='Групи',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Створено')

    class Meta:
        verbose_name = 'Користувач'
        verbose_name_plural = 'Користувачі'

    def __str__(self) -> str:
        return f'{self.name} ({self.email}) — {self.role.name}'

    @property
    def is_admin(self) -> bool:
        return self.role.name == Role.ADMIN

    def change_role(self, new_role: Role | str) -> None:
        if isinstance(new_role, str):
            new_role = Role.objects.get(name=new_role)
        self.role = new_role
        self.save(update_fields=['role'])

    def add_to_group(self, group: Group) -> None:
        self.groups.add(group)

    def remove_from_group(self, group: Group) -> None:
        self.groups.remove(group)
