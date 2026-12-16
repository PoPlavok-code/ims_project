# LMS — Система онлайн-обучения

Django REST Framework проект для размещения курсов и уроков.

## Стек технологий
- Python 3.13
- Django 6.1
- Django REST Framework
- SQLite

## Структура проекта
- `users/` — кастомная модель пользователя с авторизацией по email
- `course/` — модели Course и Lesson, CRUD через ViewSet и Generic-классы
- `ims_project/` — настройки проекта

## Эндпоинты API

### Курсы (ViewSet)
- `GET /api/courses/` — список курсов
- `POST /api/courses/` — создать курс
- `GET /api/courses/<id>/` — один курс
- `PUT /api/courses/<id>/` — изменить курс
- `DELETE /api/courses/<id>/` — удалить курс

### Уроки (Generic-классы)
- `GET /api/lessons/` — список уроков
- `POST /api/lessons/` — создать урок
- `GET /api/lessons/<id>/` — один урок
- `PUT /api/lessons/<id>/` — изменить урок
- `DELETE /api/lessons/<id>/` — удалить урок

## Запуск проекта

```bash
pip install -r requirements.txt
py manage.py migrate
py manage.py runserver