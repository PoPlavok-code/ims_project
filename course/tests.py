import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Course, Lesson, CourseSubscription

User = get_user_model()


@pytest.fixture
def owner_user(db):
    return User.objects.create_user(username="o", email="o@t.com", password="p12345678")


@pytest.fixture
def mod_user(db):
    u = User.objects.create_user(username="m", email="m@t.com", password="p12345678")
    u.groups.add(Group.objects.create(name="moderators"))
    return u


@pytest.fixture
def plain_user(db):
    return User.objects.create_user(username="p", email="p@t.com", password="p12345678")


@pytest.fixture
def course(owner_user):
    return Course.objects.create(title="C1", description="d", owner=owner_user)


@pytest.fixture
def lesson(course, owner_user):
    return Lesson.objects.create(
        course=course, title="L1", description="d",
        video_url="https://youtu.be/abc", owner=owner_user
    )


def auth(client, user):
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {RefreshToken.for_user(user).access_token}")


# ------------------------- КУРСЫ -------------------------

def test_owner_creates_course(api_client, owner_user):
    auth(api_client, owner_user)
    r = api_client.post("/api/courses/", {"title": "New", "description": "d"}, format="json")
    assert r.status_code == 201
    assert r.data["owner"] == owner_user.id


def test_moderator_cannot_create(api_client, mod_user):
    auth(api_client, mod_user)
    r = api_client.post("/api/courses/", {"title": "X", "description": "d"}, format="json")
    assert r.status_code == 403


def test_moderator_can_edit_foreign(api_client, mod_user, course):
    auth(api_client, mod_user)
    r = api_client.patch(f"/api/courses/{course.id}/", {"title": "mod edit"}, format="json")
    assert r.status_code == 200


def test_moderator_cannot_delete(api_client, mod_user, course):
    auth(api_client, mod_user)
    assert api_client.delete(f"/api/courses/{course.id}/").status_code == 403


def test_owner_can_delete_own(api_client, owner_user, course):
    auth(api_client, owner_user)
    assert api_client.delete(f"/api/courses/{course.id}/").status_code == 204


def test_plain_user_sees_only_own(api_client, plain_user, course):
    auth(api_client, plain_user)
    r = api_client.get("/api/courses/")
    assert r.status_code == 200
    assert r.data["results"] == []


def test_moderator_sees_all(api_client, mod_user, course):
    auth(api_client, mod_user)
    assert len(api_client.get("/api/courses/").data["results"]) == 1


# ------------------------- УРОКИ: CRUD + валидатор -------------------------

def test_lesson_create_valid(api_client, owner_user, course):
    auth(api_client, owner_user)
    r = api_client.post("/api/lessons/", {
        "course": course.id, "title": "L2", "description": "d",
        "video_url": "https://www.youtube.com/watch?v=xyz"
    }, format="json")
    assert r.status_code == 201
    assert Lesson.objects.filter(title="L2").exists()
    assert r.data["owner"] == owner_user.id


def test_lesson_create_rejects_non_youtube(api_client, owner_user, course):
    auth(api_client, owner_user)
    r = api_client.post("/api/lessons/", {
        "course": course.id, "title": "Bad", "description": "d",
        "video_url": "https://stepik.org/course/123"
    }, format="json")
    assert r.status_code == 400
    assert "video_url" in r.data


def test_lesson_retrieve_update_delete(api_client, owner_user, lesson):
    auth(api_client, owner_user)
    assert api_client.get(f"/api/lessons/{lesson.id}/").status_code == 200
    assert api_client.patch(f"/api/lessons/{lesson.id}/", {"title": "upd"}, format="json").status_code == 200
    assert api_client.delete(f"/api/lessons/{lesson.id}/").status_code == 204


def test_plain_user_cannot_touch_foreign_lesson(api_client, plain_user, lesson):
    auth(api_client, plain_user)
    assert api_client.get(f"/api/lessons/{lesson.id}/").status_code == 404


def test_moderator_can_edit_foreign_lesson(api_client, mod_user, lesson):
    auth(api_client, mod_user)
    assert api_client.patch(f"/api/lessons/{lesson.id}/", {"title": "mod"}, format="json").status_code == 200


# ------------------------- ПОДПИСКА -------------------------

def test_subscribe_and_is_subscribed_flag(api_client, owner_user, course):
    auth(api_client, owner_user)
    assert api_client.get(f"/api/courses/{course.id}/").data["is_subscribed"] is False
    assert api_client.post(f"/api/courses/{course.id}/subscribe/").status_code == 201
    assert api_client.get(f"/api/courses/{course.id}/").data["is_subscribed"] is True
    assert api_client.post(f"/api/courses/{course.id}/subscribe/").status_code == 400


def test_unsubscribe(api_client, owner_user, course):
    auth(api_client, owner_user)
    api_client.post(f"/api/courses/{course.id}/subscribe/")
    assert api_client.delete(f"/api/courses/{course.id}/subscribe/").status_code == 204
    assert api_client.get(f"/api/courses/{course.id}/").data["is_subscribed"] is False
    assert api_client.delete(f"/api/courses/{course.id}/subscribe/").status_code == 404


def test_subscribe_requires_auth(api_client, course):
    assert api_client.post(f"/api/courses/{course.id}/subscribe/").status_code == 401


def test_is_subscribed_false_for_other_user(api_client, mod_user, course):
    auth(api_client, mod_user)
    assert api_client.get(f"/api/courses/{course.id}/").data["is_subscribed"] is False


# ------------------------- ПАГИНАЦИЯ -------------------------

def test_lessons_pagination(api_client, owner_user, course):
    auth(api_client, owner_user)
    for i in range(12):
        Lesson.objects.create(course=course, title=f"L{i}", description="d",
                              video_url="https://youtu.be/a", owner=owner_user)
    r = api_client.get("/api/lessons/")
    assert isinstance(r.data, dict) and "results" in r.data   # пагинация включилась
    assert len(r.data["results"]) == 10
    assert r.data["next"] is not None
    assert len(api_client.get("/api/lessons/?page_size=5").data["results"]) == 5


import pytest
from unittest.mock import patch
from rest_framework_simplejwt.tokens import RefreshToken


def _auth(client, user):
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {RefreshToken.for_user(user).access_token}")


@pytest.mark.django_db
def test_create_payment_returns_url(api_client, owner_user, course):
    _auth(api_client, owner_user)
    with patch("course.payments_views.stripe_service.create_product", return_value={"id": "prod_1", "name": course.title}), \
         patch("course.payments_views.stripe_service.create_price", return_value={"id": "price_1", "unit_amount": 1000}), \
         patch("course.payments_views.stripe_service.create_checkout_session", return_value={"id": "cs_1", "url": "https://checkout.stripe.com/pay/cs_1"}):
        r = api_client.post(f"/api/payments/create/{course.id}/")
    assert r.status_code == 200
    assert r.data["url"] == "https://checkout.stripe.com/pay/cs_1"
    assert r.data["session_id"] == "cs_1"





@pytest.mark.django_db
def test_create_payment_returns_url(api_client, owner_user, course):
    auth(api_client, owner_user)
    with patch("course.payments_views.stripe_service.create_product",
               return_value={"id": "prod_1", "name": course.title}), \
         patch("course.payments_views.stripe_service.create_price",
               return_value={"id": "price_1", "unit_amount": 1000}), \
         patch("course.payments_views.stripe_service.create_checkout_session",
               return_value={"id": "cs_1", "url": "https://checkout.stripe.com/pay/cs_1"}):
        r = api_client.post(f"/api/payments/create/{course.id}/")
    assert r.status_code == 200
    assert r.data["url"] == "https://checkout.stripe.com/pay/cs_1"
    assert r.data["session_id"] == "cs_1"


@pytest.mark.django_db
def test_create_payment_course_not_found(api_client, owner_user):
    auth(api_client, owner_user)
    assert api_client.post("/api/payments/create/999999/").status_code == 404


@pytest.mark.django_db
def test_create_payment_requires_auth(api_client, course):
    assert api_client.post(f"/api/payments/create/{course.id}/").status_code == 401