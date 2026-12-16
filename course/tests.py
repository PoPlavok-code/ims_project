import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Course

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


def auth(client, user):
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {RefreshToken.for_user(user).access_token}")


def test_owner_creates_course(api_client, owner_user):
    auth(api_client, owner_user)
    r = api_client.post("/api/courses/", {"title": "New", "description": "d"}, format="json")
    assert r.status_code == 201
    assert r.data["owner"] == owner_user.id   # perform_create проставил владельца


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
    r = api_client.delete(f"/api/courses/{course.id}/")
    assert r.status_code == 403


def test_owner_can_delete_own(api_client, owner_user, course):
    auth(api_client, owner_user)
    r = api_client.delete(f"/api/courses/{course.id}/")
    assert r.status_code == 204


def test_plain_user_sees_only_own(api_client, plain_user, course):
    auth(api_client, plain_user)
    r = api_client.get("/api/courses/")
    assert r.status_code == 200
    assert r.data == []                        # чужой курс не виден


def test_moderator_sees_all(api_client, mod_user, course):
    auth(api_client, mod_user)
    r = api_client.get("/api/courses/")
    assert len(r.data) == 1                    # видит чужой