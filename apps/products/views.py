from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, viewsets

from apps.products.models import Product
from apps.products.permissions import ProductAccessPermission
from apps.products.serializers import ProductSerializer


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all().order_by("-created_at")
    serializer_class = ProductSerializer
    permission_classes = (ProductAccessPermission,)
    filter_backends = (DjangoFilterBackend, filters.SearchFilter)
    filterset_fields = ("is_active",)
    search_fields = ("name", "sku")
    http_method_names = ("get", "post", "patch", "delete", "head", "options")
