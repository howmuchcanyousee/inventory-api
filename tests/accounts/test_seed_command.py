from io import StringIO

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import call_command

from apps.accounts.permissions import Role
from apps.customers.models import Customer
from apps.orders.models import Order, OrderItem
from apps.products.models import Product
from apps.tasks.models import Task

pytestmark = pytest.mark.django_db

DEMO_EMAILS = (
    "manager@example.com",
    "sales@example.com",
    "admin@example.com",
)
ROLE_NAMES = (Role.MANAGER, Role.SALES, Role.ADMIN)


def seed_demo_data() -> None:
    call_command("seed_demo_data", stdout=StringIO())


def test_seed_command_runs_without_error_and_creates_business_data() -> None:
    seed_demo_data()

    assert Customer.objects.count() >= 3
    assert Product.objects.count() >= 3
    assert Order.objects.count() >= 3
    assert OrderItem.objects.count() >= 4
    assert Task.objects.count() >= 4


def test_seed_command_creates_groups() -> None:
    Group.objects.filter(name__in=ROLE_NAMES).delete()

    seed_demo_data()

    assert set(
        Group.objects.filter(name__in=ROLE_NAMES).values_list("name", flat=True)
    ) == set(ROLE_NAMES)


def test_seed_command_creates_demo_users() -> None:
    seed_demo_data()

    user_model = get_user_model()
    users = user_model.objects.filter(username__in=DEMO_EMAILS)
    assert set(users.values_list("username", flat=True)) == set(DEMO_EMAILS)

    admin_user = users.get(username="admin@example.com")
    assert admin_user.is_staff is True
    assert admin_user.is_superuser is True


def test_seed_command_is_idempotent() -> None:
    seed_demo_data()
    models = (Group, get_user_model(), Customer, Product, Order, OrderItem, Task)
    counts_after_first_run = tuple(model.objects.count() for model in models)

    seed_demo_data()
    counts_after_second_run = tuple(model.objects.count() for model in models)

    assert counts_after_second_run == counts_after_first_run
