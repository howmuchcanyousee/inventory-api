from secrets import token_urlsafe

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status

pytestmark = pytest.mark.django_db


def create_user_with_runtime_password():
    password = token_urlsafe(24)
    user = get_user_model().objects.create_user(
        username="jwt-user",
        password=password,
        email="jwt-user@example.com",
    )
    return user, password


def get_access_token(api_client, *, username: str, password: str) -> str:
    response = api_client.post(
        reverse("token_obtain_pair"),
        {"username": username, "password": password},
        format="json",
    )
    assert response.status_code == status.HTTP_200_OK
    return response.json()["access"]


def test_obtain_jwt_token(api_client) -> None:
    user, password = create_user_with_runtime_password()

    response = api_client.post(
        reverse("token_obtain_pair"),
        {"username": user.username, "password": password},
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    assert "access" in response.json()
    assert "refresh" in response.json()


def test_refresh_jwt_token(api_client) -> None:
    user, password = create_user_with_runtime_password()
    token_response = api_client.post(
        reverse("token_obtain_pair"),
        {"username": user.username, "password": password},
        format="json",
    )

    response = api_client.post(
        reverse("token_refresh"),
        {"refresh": token_response.json()["refresh"]},
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    assert "access" in response.json()


def test_current_user_endpoint_works_with_bearer_token(api_client) -> None:
    user, password = create_user_with_runtime_password()
    access_token = get_access_token(
        api_client,
        username=user.username,
        password=password,
    )
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")

    response = api_client.get(reverse("user-me"))

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["id"] == user.pk
    assert response.json()["username"] == user.username
    assert response.json()["email"] == user.email
    assert response.json()["roles"] == []


def test_protected_endpoint_requires_token(api_client) -> None:
    response = api_client.get(reverse("product-list"))

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
