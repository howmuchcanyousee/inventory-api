from django.shortcuts import get_object_or_404
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import filters, serializers, status, viewsets
from rest_framework.response import Response

from apps.orders.filters import OrderFilter
from apps.orders.models import Order, OrderItem
from apps.orders.permissions import OrderAccessPermission, OrderItemAccessPermission
from apps.orders.serializers import OrderItemSerializer, OrderSerializer
from apps.orders.services import OrderStateError, delete_order, delete_order_item


@extend_schema_view(
    list=extend_schema(summary="List orders"),
    retrieve=extend_schema(summary="Retrieve an order"),
    create=extend_schema(summary="Create an order"),
    partial_update=extend_schema(summary="Partially update an order"),
    destroy=extend_schema(summary="Delete an order"),
)
class OrderViewSet(viewsets.ModelViewSet):
    queryset = (
        Order.objects.select_related("customer", "created_by")
        .prefetch_related("items__product")
        .order_by("-created_at")
    )
    serializer_class = OrderSerializer
    permission_classes = (OrderAccessPermission,)
    filter_backends = (DjangoFilterBackend, filters.OrderingFilter)
    filterset_class = OrderFilter
    ordering_fields = ("created_at", "total_amount")
    ordering = ("-created_at",)
    http_method_names = ("get", "post", "patch", "delete", "head", "options")

    def perform_create(self, serializer: OrderSerializer) -> None:
        serializer.save(created_by=self.request.user)

    def destroy(self, request, *args, **kwargs) -> Response:
        order = self.get_object()
        try:
            delete_order(order)
        except OrderStateError as exc:
            raise serializers.ValidationError({"detail": str(exc)}) from exc
        return Response(status=status.HTTP_204_NO_CONTENT)


@extend_schema_view(
    create=extend_schema(summary="Add an item to an order"),
    partial_update=extend_schema(summary="Partially update an order item"),
    destroy=extend_schema(summary="Delete an order item"),
)
class OrderItemViewSet(viewsets.GenericViewSet):
    serializer_class = OrderItemSerializer
    permission_classes = (OrderItemAccessPermission,)
    lookup_url_kwarg = "item_id"
    http_method_names = ("post", "patch", "delete", "options")

    def get_queryset(self):
        return OrderItem.objects.select_related("order", "product").filter(
            order_id=self.kwargs["order_id"]
        )

    def get_order(self) -> Order:
        return get_object_or_404(Order, pk=self.kwargs["order_id"])

    def get_serializer_context(self) -> dict:
        context = super().get_serializer_context()
        context["order"] = self.get_order()
        return context

    def create(self, request, *args, **kwargs) -> Response:
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def partial_update(self, request, *args, **kwargs) -> Response:
        item = self.get_object()
        serializer = self.get_serializer(item, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def destroy(self, request, *args, **kwargs) -> Response:
        item = self.get_object()
        try:
            delete_order_item(item)
        except OrderStateError as exc:
            raise serializers.ValidationError({"detail": str(exc)}) from exc
        return Response(status=status.HTTP_204_NO_CONTENT)
