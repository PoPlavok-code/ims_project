# LMS — права доступа и JWT (DRF)

## Установка и запуск
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver

## Тесты
python -m pytest -v

## Настройка группы модераторов
Через /admin/: Groups → Add → имя `moderators` → добавить пользователя в группу.

## Что реализовано
- Задание 1: CRUD пользователей + регистрация (открыта анонимно), JWT-авторизация,
  все остальные эндпоинты закрыты авторизацией.
- Задание 2: группа `moderators` — видит и редактирует любые курсы/уроки,
  но не может создавать и удалять.
- Задание 3: обычный пользователь видит/редактирует/удаляет только свои курсы/уроки
  (фильтр в get_queryset + has_object_permission).
- 13 pytest-тестов покрывают все сценарии.