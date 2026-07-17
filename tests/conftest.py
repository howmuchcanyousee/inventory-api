from decimal import Decimal

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AbstractUser, Group
from rest_framework.test import APIClient

from apps.accounts.permissions import Role
from apps.customers.models import Customer
from apps.orders.models import Order, OrderItem
from apps.products.models import Product
from apps.tasks.models import Task


def create_role_user(*, username: str, role: str) -> AbstractUser:
    user = get_user_model().objects.create_user(username=username)
    user.groups.add(Group.objects.get(name=role))
    return user


@pytest.fixture
def api_client() -> APIClient:
    return APIClient()


@pytest.fixture
def user(db) -> AbstractUser:
    return get_user_model().objects.create_user(username="test-user")


@pytest.fixture
def authenticated_client(user) -> APIClient:
    client = APIClient()
    client.force_authenticate(user=user)
    return client


@pytest.fixture
def manager_user(db) -> AbstractUser:
    return create_role_user(username="manager-user", role=Role.MANAGER)


@pytest.fixture
def sales_user(db) -> AbstractUser:
    return create_role_user(username="sales-user", role=Role.SALES)


@pytest.fixture
def admin_user(db) -> AbstractUser:
    return create_role_user(username="admin-user", role=Role.ADMIN)


@pytest.fixture
def manager_client(manager_user) -> APIClient:
    client = APIClient()
    client.force_authenticate(user=manager_user)
    return client


@pytest.fixture
def admin_client(admin_user) -> APIClient:
    client = APIClient()
    client.force_authenticate(user=admin_user)
    return client


@pytest.fixture
def customer(db) -> Customer:
    return Customer.objects.create(
        name="Alice Johnson",
        email="alice@example.com",
        company_name="Acme Inc.",
    )


@pytest.fixture
def product(db) -> Product:
    return Product.objects.create(
        name="Wireless Mouse",
        sku="MOUSE-001",
        price=Decimal("49.90"),
        stock_quantity=25,
    )


@pytest.fixture
def order(customer, user) -> Order:
    return Order.objects.create(customer=customer, created_by=user)


@pytest.fixture
def order_item(order, product) -> OrderItem:
    return OrderItem.objects.create(order=order, product=product, quantity=2)


@pytest.fixture
def task(user, customer, order) -> Task:
    return Task.objects.create(
        title="Call customer",
        assigned_to=user,
        customer=customer,
        order=order,
    )
