import pytest
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.test import RequestFactory

from apps.orders.admin import OrderAdmin, OrderItemAdmin, OrderItemAdminForm
from apps.orders.models import Order, OrderItem

pytestmark = pytest.mark.django_db


@pytest.fixture
def admin_request():
    request = RequestFactory().get("/admin/")
    request.user = get_user_model().objects.create_superuser(
        username="site-admin",
        password=None,
    )
    return request


def test_order_admin_disables_bulk_delete() -> None:
    model_admin = OrderAdmin(Order, admin.site)

    assert model_admin.actions is None


def test_order_item_admin_disables_bulk_delete() -> None:
    model_admin = OrderItemAdmin(OrderItem, admin.site)

    assert model_admin.actions is None


@pytest.mark.parametrize("order_status", (Order.Status.PAID, Order.Status.SHIPPED))
def test_order_admin_cannot_delete_paid_or_shipped_order(
    admin_request,
    customer,
    user,
    order_status,
) -> None:
    order = Order.objects.create(
        customer=customer,
        created_by=user,
        status=order_status,
    )
    model_admin = OrderAdmin(Order, admin.site)

    assert model_admin.has_delete_permission(admin_request, order) is False


def test_cancelled_order_is_read_only_in_admin(
    admin_request,
    customer,
    user,
) -> None:
    order = Order.objects.create(
        customer=customer,
        created_by=user,
        status=Order.Status.CANCELLED,
    )
    model_admin = OrderAdmin(Order, admin.site)

    assert model_admin.has_change_permission(admin_request, order) is False


def test_existing_order_item_product_is_read_only(order_item) -> None:
    form = OrderItemAdminForm(instance=order_item)

    assert form.fields["product"].disabled is True
