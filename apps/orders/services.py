from django.db import transaction

from apps.orders.models import Order, OrderItem
from apps.products.models import Product


class OrderStateError(Exception):
    pass


def ensure_order_is_editable(order: Order) -> None:
    if not order.can_edit:
        raise OrderStateError("Cancelled orders cannot be modified.")


@transaction.atomic
def update_order(order: Order, validated_data: dict) -> Order:
    locked_order = Order.objects.select_for_update().get(pk=order.pk)
    ensure_order_is_editable(locked_order)

    for field, value in validated_data.items():
        setattr(locked_order, field, value)
    locked_order.save()
    return locked_order


@transaction.atomic
def delete_order(order: Order) -> None:
    locked_order = Order.objects.select_for_update().get(pk=order.pk)
    if not locked_order.can_delete:
        raise OrderStateError("Paid or shipped orders cannot be deleted.")
    locked_order.delete()


@transaction.atomic
def create_order_item(
    *,
    order: Order,
    product: Product,
    quantity: int,
) -> OrderItem:
    locked_order = Order.objects.select_for_update().get(pk=order.pk)
    ensure_order_is_editable(locked_order)
    return OrderItem.objects.create(
        order=locked_order,
        product=product,
        quantity=quantity,
    )


@transaction.atomic
def update_order_item(item: OrderItem, validated_data: dict) -> OrderItem:
    locked_order = Order.objects.select_for_update().get(pk=item.order_id)
    ensure_order_is_editable(locked_order)

    for field, value in validated_data.items():
        setattr(item, field, value)
    item.order = locked_order
    item.save()
    return item


@transaction.atomic
def delete_order_item(item: OrderItem) -> None:
    locked_order = Order.objects.select_for_update().get(pk=item.order_id)
    ensure_order_is_editable(locked_order)
    item.order = locked_order
    item.delete()
