import os
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'user_management.settings')

import django

django.setup()

from django.core.exceptions import ValidationError
from django.core.validators import validate_email

from users.models import Group, Role, User


def ensure_default_roles() -> tuple[Role, Role]:
    admin_role, _ = Role.objects.get_or_create(
        name=Role.ADMIN,
        defaults={'description': 'Адміністратор системи з повними правами'},
    )
    user_role, _ = Role.objects.get_or_create(
        name=Role.USER,
        defaults={'description': 'Звичайний користувач системи'},
    )
    return admin_role, user_role


def seed_initial_data() -> None:
    admin_role, user_role = ensure_default_roles()

    devs, _ = Group.objects.get_or_create(
        name='Developers',
        defaults={'description': 'Команда розробників'},
    )
    support, _ = Group.objects.get_or_create(
        name='Support',
        defaults={'description': 'Команда підтримки користувачів'},
    )

    olena, _ = User.objects.get_or_create(
        email='olena@example.com',
        defaults={'name': 'Олена Коваленко', 'role': admin_role},
    )
    andrii, _ = User.objects.get_or_create(
        email='andrii@example.com',
        defaults={'name': 'Андрій Шевченко', 'role': user_role},
    )
    mariia, _ = User.objects.get_or_create(
        email='mariia@example.com',
        defaults={'name': 'Марія Бондаренко', 'role': user_role},
    )

    olena.add_to_group(devs)
    andrii.add_to_group(devs)
    mariia.add_to_group(support)


def list_users() -> None:
    users = User.objects.select_related('role').prefetch_related('groups').order_by('id')
    if not users:
        print('Користувачів ще немає.')
        return
    print('\nСписок користувачів:')
    for user in users:
        group_names = ', '.join(g.name for g in user.groups.all()) or 'немає'
        print(
            f'  [{user.id}] {user.name} | {user.email} | '
            f'роль: {user.role.name} | групи: {group_names}'
        )


def list_groups() -> None:
    groups = Group.objects.prefetch_related('members').order_by('id')
    if not groups:
        print('Груп ще немає.')
        return
    print('\nСписок груп:')
    for group in groups:
        member_names = ', '.join(u.name for u in group.members.all()) or 'порожня'
        print(f'  [{group.id}] {group.name}: {member_names}')


def run_demo() -> None:
    print('=== Демонстрація системи керування користувачами та ролями ===')
    seed_initial_data()
    list_users()
    list_groups()

    print('\n--- 1. Зміна ролі користувача (Андрій Шевченко: user -> admin) ---')
    andrii = User.objects.get(email='andrii@example.com')
    andrii.change_role(Role.ADMIN)
    print(f'Оновлено: {andrii}')

    print('\n--- 2. Додавання нового користувача та призначення його до групи ---')
    user_role = Role.objects.get(name=Role.USER)
    taras, created = User.objects.get_or_create(
        email='taras@example.com',
        defaults={'name': 'Тарас Мельник', 'role': user_role},
    )
    devs = Group.objects.get(name='Developers')
    taras.add_to_group(devs)
    status = 'Створено' if created else 'Знайдено'
    print(f'{status} користувача: {taras} та додано до групи "{devs.name}"')

    list_users()
    list_groups()


def interactive_menu() -> None:
    ensure_default_roles()
    if not User.objects.exists():
        seed_initial_data()

    while True:
        print(
            '\n--- Система керування користувачами ---\n'
            '1. Показати всіх користувачів\n'
            '2. Створити нового користувача\n'
            '3. Змінити роль користувача (admin / user)\n'
            '4. Створити групу\n'
            '5. Додати користувача до групи\n'
            '6. Видалити користувача з групи\n'
            '7. Показати групи та учасників\n'
            '0. Вихід'
        )
        choice = input('Оберіть дію: ').strip()

        if choice == '1':
            list_users()
        elif choice == '2':
            name = input("Ім'я користувача: ").strip()
            email = input('Електронна пошта: ').strip()
            role_name = input('Роль (admin/user) [user]: ').strip().lower() or Role.USER
            try:
                validate_email(email)
                role = Role.objects.get(name=role_name)
                if User.objects.filter(email=email).exists():
                    print('Користувач з такою поштою вже існує.')
                    continue
                user = User.objects.create(name=name, email=email, role=role)
                print(f'Створено користувача: {user}')
            except ValidationError:
                print('Некоректний формат електронної пошти.')
            except Role.DoesNotExist:
                print('Невідома роль. Доступні: admin, user.')
        elif choice == '3':
            list_users()
            email = input('Введіть email користувача: ').strip()
            new_role = input('Нова роль (admin/user): ').strip().lower()
            try:
                user = User.objects.get(email=email)
                user.change_role(new_role)
                print(f'Роль оновлено: {user}')
            except User.DoesNotExist:
                print('Користувача не знайдено.')
            except Role.DoesNotExist:
                print('Невідома роль. Доступні: admin, user.')
        elif choice == '4':
            group_name = input('Назва нової групи: ').strip()
            description = input('Опис групи (необов\'язково): ').strip()
            group, created = Group.objects.get_or_create(
                name=group_name,
                defaults={'description': description},
            )
            if created:
                print(f'Групу "{group.name}" створено.')
            else:
                print(f'Група "{group.name}" вже існує.')
        elif choice == '5':
            list_users()
            list_groups()
            email = input('Email користувача: ').strip()
            group_name = input('Назва групи: ').strip()
            try:
                user = User.objects.get(email=email)
                group = Group.objects.get(name=group_name)
                user.add_to_group(group)
                print(f'Користувача {user.name} додано до групи "{group.name}".')
            except User.DoesNotExist:
                print('Користувача не знайдено.')
            except Group.DoesNotExist:
                print('Групу не знайдено.')
        elif choice == '6':
            list_users()
            list_groups()
            email = input('Email користувача: ').strip()
            group_name = input('Назва групи: ').strip()
            try:
                user = User.objects.get(email=email)
                group = Group.objects.get(name=group_name)
                user.remove_from_group(group)
                print(f'Користувача {user.name} видалено з групи "{group.name}".')
            except User.DoesNotExist:
                print('Користувача не знайдено.')
            except Group.DoesNotExist:
                print('Групу не знайдено.')
        elif choice == '7':
            list_groups()
        elif choice == '0':
            print('До побачення!')
            break
        else:
            print('Невідомий пункт меню.')


if __name__ == '__main__':
    if '--demo' in sys.argv:
        run_demo()
    else:
        interactive_menu()
