from rest_framework import serializers

from apps.orders.models import Order, OrderItem
from apps.orders.services import (
    OrderStateError,
    create_order_item,
    update_order,
    update_order_item,
)


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = (
            "id",
            "order",
            "product",
            "quantity",
            "unit_price",
            "total_price",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "order",
            "unit_price",
            "total_price",
            "created_at",
            "updated_at",
        )

    def validate_product(self, product):
        if self.instance is not None and product != self.instance.product:
            raise serializers.ValidationError(
                "Product cannot be changed. Delete the item and add a new one."
            )
        return product

    def create(self, validated_data: dict) -> OrderItem:
        try:
            return create_order_item(
                order=self.context["order"],
                product=validated_data["product"],
                quantity=validated_data["quantity"],
            )
        except OrderStateError as exc:
            raise serializers.ValidationError({"detail": str(exc)}) from exc

    def update(self, instance: OrderItem, validated_data: dict) -> OrderItem:
        try:
            return update_order_item(instance, validated_data)
        except OrderStateError as exc:
            raise serializers.ValidationError({"detail": str(exc)}) from exc


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = (
            "id",
            "customer",
            "status",
            "total_amount",
            "created_by",
            "items",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "total_amount",
            "created_by",
            "items",
            "created_at",
            "updated_at",
        )

    def update(self, instance: Order, validated_data: dict) -> Order:
        try:
            return update_order(instance, validated_data)
        except OrderStateError as exc:
            raise serializers.ValidationError({"detail": str(exc)}) from exc
