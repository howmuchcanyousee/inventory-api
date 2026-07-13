from decimal import Decimal

import pytest
from django.urls import reverse
from rest_framework import status

from apps.products.models import Product
from apps.tasks.models import Task

pytestmark = pytest.mark.django_db


def create_product() -> Product:
    return Product.objects.create(
        name="Wireless Mouse",
        sku="MOUSE-001",
        price=Decimal("49.90"),
        stock_quantity=25,
    )


def test_authenticated_user_cannot_delete_product(authenticated_client) -> None:
    product = create_product()

    response = authenticated_client.delete(reverse("product-detail", args=[product.pk]))

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert Product.objects.filter(pk=product.pk).exists()


def test_manager_can_create_product(manager_client) -> None:
    response = manager_client.post(
        reverse("product-list"),
        {
            "name": "Wireless Mouse",
            "sku": "MOUSE-001",
            "price": "49.90",
            "stock_quantity": 25,
        },
        format="json",
    )

    assert response.status_code == status.HTTP_201_CREATED
    assert Product.objects.filter(sku="MOUSE-001").exists()


def test_admin_can_delete_product(admin_client) -> None:
    product = create_product()

    response = admin_client.delete(reverse("product-detail", args=[product.pk]))

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert not Product.objects.filter(pk=product.pk).exists()


def test_assigned_user_can_edit_own_task(authenticated_client, user) -> None:
    task = Task.objects.create(title="Call customer", assigned_to=user)

    response = authenticated_client.patch(
        reverse("task-detail", args=[task.pk]),
        {"status": Task.Status.IN_PROGRESS},
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    task.refresh_from_db()
    assert task.status == Task.Status.IN_PROGRESS


def test_user_cannot_edit_another_users_task(
    authenticated_client,
    manager,
) -> None:
    task = Task.objects.create(title="Prepare invoice", assigned_to=manager)

    response = authenticated_client.patch(
        reverse("task-detail", args=[task.pk]),
        {"status": Task.Status.IN_PROGRESS},
        format="json",
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN
    task.refresh_from_db()
    assert task.status == Task.Status.TODO


def test_manager_can_edit_another_users_task(manager_client, user) -> None:
    task = Task.objects.create(title="Prepare invoice", assigned_to=user)

    response = manager_client.patch(
        reverse("task-detail", args=[task.pk]),
        {"status": Task.Status.IN_PROGRESS},
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    task.refresh_from_db()
    assert task.status == Task.Status.IN_PROGRESS
