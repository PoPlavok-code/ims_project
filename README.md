# LMS — Система онлайн-обучения

Django REST Framework проект для размещения курсов и уроков.

## Стек технологий
- Python 3.13
- Django 6.1
- Django REST Framework
- SQLite
- pytest + pytest-cov (тесты и покрытие)

## Структура проекта
- `users/` — кастомная модель пользователя с авторизацией по email
- `course/` — модели `Course`, `Lesson`, `CourseSubscription`; CRUD через ViewSet и Generic-классы; валидатор ссылок (`validators.py`); пагинация (`paginators.py`)
- `ims_project/` — настройки проекта

## Эндпоинты API

### Курсы (ViewSet)
- `GET /api/courses/` — список курсов (пагинация)
- `POST /api/courses/` — создать курс
- `GET /api/courses/<id>/` — один курс (+ поле `is_subscribed`)
- `PUT /api/courses/<id>/` — изменить курс
- `DELETE /api/courses/<id>/` — удалить курс

### Уроки (Generic-классы)
- `GET /api/lessons/` — список уроков (пагинация)
- `POST /api/lessons/` — создать урок
- `GET /api/lessons/<id>/` — один урок
- `PUT /api/lessons/<id>/` — изменить урок
- `DELETE /api/lessons/<id>/` — удалить урок

### Подписка (APIView)
- `POST /api/courses/<id>/subscribe/` — оформить подписку на курс
- `DELETE /api/courses/<id>/subscribe/` — отписаться от курса
- В ответе курса поле `is_subscribed` показывает, подписан ли текущий пользователь

## Валидация и пагинация
- **Валидатор ссылок** (`course/validators.py`, класс `YouTubeOnlyValidator`): в поле `video_url` урока разрешены только ссылки на `youtube.com` / `youtu.be`; сторонние ресурсы отклоняются с ошибкой `400`.
- **Пагинация** (`course/paginators.py`, класс `CustomPagination`): `page_size = 10`, параметр `page_size`, `max_page_size = 50`; подключена к списку курсов и уроков через `pagination_class`.
- **Модель подписки** соответствует 3NF: хранит только связи `user` (FK) и `course` (FK) с ограничением `unique_together`, без избыточных и транзитивных зависимостей.

## Запуск проекта
```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## Тесты и покрытие

Тесты покрывают:
- CRUD уроков (создание, чтение, изменение, удаление)
- Валидатор ссылок (принимает только youtube.com / youtu.be, отклоняет сторонние)
- Права доступа (owner / moderator / обычный пользователь)
- Подписку на курс и признак `is_subscribed`
- Пагинацию

Запуск с замером покрытия:
```bash
pip install pytest pytest-cov
pytest --cov=course --cov-report=html --cov-report=term
```

Итог покрытия:
```text
course\tests.py         100%
course\validators.py    100%
course\views.py          98%
course\serializers.py    96%
TOTAL                    98%
```

Результат HTML-отчёта — в папке `htmlcov/` (добавлена в `.gitignore`).