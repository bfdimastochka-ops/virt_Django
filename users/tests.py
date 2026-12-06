from django.test import TestCase

from .models import Group, Role, User


class UserRoleManagementTests(TestCase):
    def setUp(self) -> None:
        self.admin_role = Role.objects.create(name=Role.ADMIN, description='Admin role')
        self.user_role = Role.objects.create(name=Role.USER, description='Regular user role')
        self.devs_group = Group.objects.create(name='Developers', description='Dev team')
        self.support_group = Group.objects.create(name='Support', description='Support team')

    def test_create_users_with_roles(self) -> None:
        admin = User.objects.create(
            name='Олена Коваленко',
            email='olena@example.com',
            role=self.admin_role,
        )
        regular = User.objects.create(
            name='Андрій Шевченко',
            email='andrii@example.com',
            role=self.user_role,
        )

        self.assertTrue(admin.is_admin)
        self.assertFalse(regular.is_admin)
        self.assertEqual(self.admin_role.users.count(), 1)
        self.assertEqual(self.user_role.users.count(), 1)

    def test_change_user_role(self) -> None:
        user = User.objects.create(
            name='Андрій Шевченко',
            email='andrii@example.com',
            role=self.user_role,
        )
        self.assertFalse(user.is_admin)

        user.change_role(Role.ADMIN)
        user.refresh_from_db()
        self.assertTrue(user.is_admin)
        self.assertEqual(user.role, self.admin_role)

        user.change_role(self.user_role)
        user.refresh_from_db()
        self.assertFalse(user.is_admin)

    def test_add_and_remove_user_from_group(self) -> None:
        user = User.objects.create(
            name='Марія Бондаренко',
            email='mariia@example.com',
            role=self.user_role,
        )

        user.add_to_group(self.devs_group)
        user.add_to_group(self.support_group)
        self.assertEqual(user.groups.count(), 2)
        self.assertIn(user, self.devs_group.members.all())

        user.remove_from_group(self.devs_group)
        self.assertEqual(user.groups.count(), 1)
        self.assertNotIn(user, self.devs_group.members.all())
