import pytest
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()


@pytest.fixture
def owner(db):
    return User.objects.create_user(
        username="owner", email="owner@test.com", password="pass12345",
        first_name="Own", last_name="Er", phone="+700", city="SPb",
    )


@pytest.fixture
def stranger(db):
    return User.objects.create_user(
        username="str", email="str@test.com", password="pass12345",
        first_name="Str", last_name="Anger",
    )


def auth(client, user):
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {RefreshToken.for_user(user).access_token}")


def test_register_open_to_anonymous(api_client, db):
    r = api_client.post("/api/users/", {
        "username": "new", "email": "new@test.com", "password": "pass12345",
    }, format="json")
    assert r.status_code == 201
    assert "password" not in r.data


def test_token_obtain(api_client, owner):
    r = api_client.post("/api/token/", {"email": "owner@test.com", "password": "pass12345"}, format="json")
    assert r.status_code == 200
    assert "access" in r.data and "refresh" in r.data


def test_me_returns_private_profile(api_client, owner):
    auth(api_client, owner)
    r = api_client.get("/api/users/me/")
    assert r.status_code == 200
    assert r.data["last_name"] == "Er"


def test_other_profile_is_public(api_client, owner, stranger):
    auth(api_client, owner)
    r = api_client.get(f"/api/users/{stranger.id}/")
    assert r.status_code == 200
    assert "password" not in r.data           # пароль не светится
    assert "last_name" not in r.data          # фамилия скрыта


def test_cannot_edit_other_profile(api_client, owner, stranger):
    auth(api_client, owner)
    r = api_client.patch(f"/api/users/{stranger.id}/", {"first_name": "Hacked"}, format="json")
    assert r.status_code == 403


def test_can_edit_own_profile(api_client, owner):
    auth(api_client, owner)
    r = api_client.patch(f"/api/users/{owner.id}/", {"city": "Kazan"}, format="json")
    assert r.status_code == 200
    owner.refresh_from_db()
    assert owner.city == "Kazan"