# Система керування користувачами та ролями (Django)

Навчальний Django-проєкт для керування користувачами, їхніми ролями (`admin`, `user`) та групами.

## Структура моделей (`users/models.py`)

- **`Role`** — роль користувача (`admin` або `user`) з описом.
- **`Group`** — група користувачів (`name`, `description`, `created_at`).
- **`User`** — користувач (`name`, `email`, `role`, `groups`, `created_at`) із методами:
  - `change_role(new_role)` — зміна ролі користувача;
  - `add_to_group(group)` — додавання користувача до групи;
  - `remove_from_group(group)` — видалення користувача з групи.

## Швидкий старт

1. Створіть та активуйте віртуальне оточення:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
2. Встановіть залежності:
   ```powershell
   pip install -r requirements.txt
   ```
3. Застосуйте міграції:
   ```powershell
   python manage.py migrate
   ```
4. Запустіть демонстрацію або інтерактивне меню:
   ```powershell
   python main.py --demo
   python main.py
   ```
5. Запустіть тести:
   ```powershell
   python manage.py test
   ```
