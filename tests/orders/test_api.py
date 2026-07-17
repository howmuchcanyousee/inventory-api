from decimal import Decimal

import pytest
from django.urls import reverse
from rest_framework import status

from apps.orders.models import Order, OrderItem
from apps.products.models import Product

pytestmark = pytest.mark.django_db


def test_sales_user_can_create_order(api_client, customer, sales_user) -> None:
    api_client.force_authenticate(user=sales_user)

    response = api_client.post(
        reverse("order-list"),
        {"customer": customer.pk},
        format="json",
    )

    assert response.status_code == status.HTTP_201_CREATED
    assert response.json()["status"] == Order.Status.DRAFT
    assert response.json()["total_amount"] == "0.00"
    assert response.json()["created_by"] == sales_user.pk


def test_add_order_item_sets_prices_and_recalculates_total(
    manager_client,
    order,
    product,
) -> None:
    response = manager_client.post(
        reverse("order-item-list", args=[order.pk]),
        {"product": product.pk, "quantity": 2},
        format="json",
    )

    assert response.status_code == status.HTTP_201_CREATED
    assert response.json()["unit_price"] == "49.90"
    assert response.json()["total_price"] == "99.80"
    order.refresh_from_db()
    assert order.total_amount == Decimal("99.80")


def test_unit_price_is_fixed_when_product_price_changes(order, product) -> None:
    item = OrderItem.objects.create(order=order, product=product, quantity=1)

    product.price = Decimal("59.90")
    product.save()
    item.refresh_from_db()

    assert item.unit_price == Decimal("49.90")


def test_order_total_is_sum_of_all_items(order, product) -> None:
    second_product = Product.objects.create(
        name="Mechanical Keyboard",
        sku="KEYBOARD-001",
        price=Decimal("100.00"),
        stock_quantity=10,
    )

    OrderItem.objects.create(order=order, product=product, quantity=2)
    OrderItem.objects.create(order=order, product=second_product, quantity=1)

    order.refresh_from_db()
    assert order.total_amount == Decimal("199.80")


def test_patch_item_quantity_recalculates_total(
    manager_client,
    order,
    order_item,
) -> None:
    response = manager_client.patch(
        reverse("order-item-detail", args=[order.pk, order_item.pk]),
        {"quantity": 3},
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["total_price"] == "149.70"
    order.refresh_from_db()
    assert order.total_amount == Decimal("149.70")


def test_order_item_product_cannot_be_changed(
    manager_client,
    order,
    order_item,
) -> None:
    another_product = Product.objects.create(
        name="Mechanical Keyboard",
        sku="KEYBOARD-001",
        price=Decimal("100.00"),
        stock_quantity=10,
    )

    response = manager_client.patch(
        reverse("order-item-detail", args=[order.pk, order_item.pk]),
        {"product": another_product.pk},
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    order_item.refresh_from_db()
    assert order_item.product_id != another_product.pk
    assert order_item.unit_price == Decimal("49.90")


def test_delete_item_recalculates_total(
    manager_client,
    order,
    order_item,
) -> None:
    response = manager_client.delete(
        reverse("order-item-detail", args=[order.pk, order_item.pk])
    )

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert not OrderItem.objects.filter(pk=order_item.pk).exists()
    order.refresh_from_db()
    assert order.total_amount == Decimal("0.00")


@pytest.mark.parametrize("order_status", (Order.Status.PAID, Order.Status.SHIPPED))
def test_paid_or_shipped_order_cannot_be_deleted(
    admin_client,
    customer,
    user,
    order_status,
) -> None:
    order = Order.objects.create(
        customer=customer,
        created_by=user,
        status=order_status,
    )

    response = admin_client.delete(reverse("order-detail", args=[order.pk]))

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert Order.objects.filter(pk=order.pk).exists()


def test_cancelled_order_cannot_be_patched(manager_client, customer, user) -> None:
    order = Order.objects.create(
        customer=customer,
        created_by=user,
        status=Order.Status.CANCELLED,
    )

    response = manager_client.patch(
        reverse("order-detail", args=[order.pk]),
        {"status": Order.Status.DRAFT},
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    order.refresh_from_db()
    assert order.status == Order.Status.CANCELLED


def test_cancelled_order_items_cannot_be_modified(
    manager_client,
    customer,
    product,
    user,
) -> None:
    order = Order.objects.create(
        customer=customer,
        created_by=user,
        status=Order.Status.CANCELLED,
    )

    response = manager_client.post(
        reverse("order-item-list", args=[order.pk]),
        {"product": product.pk, "quantity": 1},
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert order.items.count() == 0


def test_filter_orders_by_status(authenticated_client, customer, user) -> None:
    Order.objects.create(customer=customer, created_by=user)
    paid_order = Order.objects.create(
        customer=customer,
        created_by=user,
        status=Order.Status.PAID,
    )

    response = authenticated_client.get(
        reverse("order-list"),
        {"status": Order.Status.PAID},
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["count"] == 1
    assert response.json()["results"][0]["id"] == paid_order.pk


def test_order_orders_by_total_amount(
    authenticated_client,
    customer,
    product,
    user,
) -> None:
    expensive_order = Order.objects.create(
        customer=customer,
        created_by=user,
    )
    inexpensive_order = Order.objects.create(
        customer=customer,
        created_by=user,
    )
    OrderItem.objects.create(order=expensive_order, product=product, quantity=3)
    OrderItem.objects.create(order=inexpensive_order, product=product, quantity=1)

    response = authenticated_client.get(
        reverse("order-list"),
        {"ordering": "total_amount"},
    )

    assert response.status_code == status.HTTP_200_OK
    assert [order["id"] for order in response.json()["results"]] == [
        inexpensive_order.pk,
        expensive_order.pk,
    ]


@pytest.mark.parametrize("quantity", (0, -1))
def test_item_quantity_must_be_positive(
    manager_client,
    order,
    product,
    quantity,
) -> None:
    response = manager_client.post(
        reverse("order-item-list", args=[order.pk]),
        {"product": product.pk, "quantity": quantity},
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "quantity" in response.json()
