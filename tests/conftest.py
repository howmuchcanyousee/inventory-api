import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from rest_framework.test import APIClient

from apps.accounts.permissions import Role


def create_role_user(*, username: str, role: str):
    user = get_user_model().objects.create_user(username=username)
    user.groups.add(Group.objects.get(name=role))
    return user


@pytest.fixture
def api_client() -> APIClient:
    return APIClient()


@pytest.fixture
def user(db):
    return get_user_model().objects.create_user(username="test-user")


@pytest.fixture
def authenticated_client(user) -> APIClient:
    client = APIClient()
    client.force_authenticate(user=user)
    return client


@pytest.fixture
def manager(db):
    return create_role_user(username="manager-user", role=Role.MANAGER)


@pytest.fixture
def manager_client(manager) -> APIClient:
    client = APIClient()
    client.force_authenticate(user=manager)
    return client


@pytest.fixture
def admin(db):
    return create_role_user(username="admin-user", role=Role.ADMIN)


@pytest.fixture
def admin_client(admin) -> APIClient:
    client = APIClient()
    client.force_authenticate(user=admin)
    return client
