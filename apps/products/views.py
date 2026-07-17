from django.db.models.deletion import ProtectedError
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import filters, serializers, viewsets

from apps.products.models import Product
from apps.products.permissions import ProductAccessPermission
from apps.products.serializers import ProductSerializer


@extend_schema_view(
    list=extend_schema(summary="List products"),
    retrieve=extend_schema(summary="Retrieve a product"),
    create=extend_schema(summary="Create a product"),
    partial_update=extend_schema(summary="Partially update a product"),
    destroy=extend_schema(summary="Delete a product"),
)
class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all().order_by("-created_at")
    serializer_class = ProductSerializer
    permission_classes = (ProductAccessPermission,)
    filter_backends = (
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    )
    filterset_fields = ("is_active",)
    search_fields = ("name", "sku")
    ordering_fields = ("price", "stock_quantity", "created_at")
    ordering = ("-created_at",)
    http_method_names = ("get", "post", "patch", "delete", "head", "options")

    def perform_destroy(self, instance: Product) -> None:
        try:
            instance.delete()
        except ProtectedError as exc:
            raise serializers.ValidationError(
                {"detail": "Product cannot be deleted while it is used in orders."}
            ) from exc
