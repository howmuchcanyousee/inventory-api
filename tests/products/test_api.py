from decimal import Decimal

import pytest
from django.urls import reverse
from rest_framework import status

from apps.products.models import Product

pytestmark = pytest.mark.django_db


def create_product(
    *,
    name: str = "Wireless Mouse",
    sku: str = "MOUSE-001",
    is_active: bool = True,
) -> Product:
    return Product.objects.create(
        name=name,
        sku=sku,
        price=Decimal("49.90"),
        stock_quantity=25,
        is_active=is_active,
    )


def test_create_product(manager_client) -> None:
    payload = {
        "name": "Wireless Mouse",
        "sku": "MOUSE-001",
        "description": "Ergonomic wireless mouse",
        "price": "49.90",
        "stock_quantity": 25,
    }

    response = manager_client.post(reverse("product-list"), payload, format="json")

    assert response.status_code == status.HTTP_201_CREATED
    assert response.json()["sku"] == payload["sku"]
    assert response.json()["is_active"] is True
    assert Product.objects.filter(sku=payload["sku"]).exists()


def test_unauthenticated_user_cannot_create_product(api_client) -> None:
    response = api_client.post(
        reverse("product-list"),
        {
            "name": "Wireless Mouse",
            "sku": "MOUSE-001",
            "price": "49.90",
            "stock_quantity": 25,
        },
        format="json",
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_list_products(authenticated_client) -> None:
    create_product()
    create_product(name="Mechanical Keyboard", sku="KEYBOARD-001")

    response = authenticated_client.get(reverse("product-list"))

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["count"] == 2
    assert len(response.json()["results"]) == 2


def test_retrieve_product(authenticated_client) -> None:
    product = create_product()

    response = authenticated_client.get(reverse("product-detail", args=[product.pk]))

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["id"] == product.pk
    assert response.json()["sku"] == product.sku


def test_filter_products_by_is_active(authenticated_client) -> None:
    create_product()
    create_product(name="Archived Mouse", sku="MOUSE-OLD", is_active=False)

    response = authenticated_client.get(reverse("product-list"), {"is_active": "false"})

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["count"] == 1
    assert response.json()["results"][0]["sku"] == "MOUSE-OLD"


def test_search_products_by_sku(authenticated_client) -> None:
    create_product()
    create_product(name="Mechanical Keyboard", sku="KEYBOARD-001")

    response = authenticated_client.get(
        reverse("product-list"), {"search": "KEYBOARD-001"}
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["count"] == 1
    assert response.json()["results"][0]["sku"] == "KEYBOARD-001"


def test_patch_product(manager_client) -> None:
    product = create_product()

    response = manager_client.patch(
        reverse("product-detail", args=[product.pk]),
        {"price": "44.90", "stock_quantity": 20},
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    product.refresh_from_db()
    assert product.price == Decimal("44.90")
    assert product.stock_quantity == 20


def test_delete_product(admin_client) -> None:
    product = create_product()

    response = admin_client.delete(reverse("product-detail", args=[product.pk]))

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert not Product.objects.filter(pk=product.pk).exists()


@pytest.mark.parametrize(
    ("field", "value"),
    (("price", "-0.01"), ("stock_quantity", -1)),
)
def test_negative_product_value_returns_bad_request(
    manager_client,
    field: str,
    value: str | int,
) -> None:
    payload = {
        "name": "Invalid Product",
        "sku": f"INVALID-{field}",
        "price": "10.00",
        "stock_quantity": 1,
    }
    payload[field] = value

    response = manager_client.post(reverse("product-list"), payload, format="json")

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert field in response.json()
