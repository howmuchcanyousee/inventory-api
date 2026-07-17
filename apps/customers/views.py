from django.db.models.deletion import ProtectedError
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import filters, serializers, viewsets

from apps.customers.models import Customer
from apps.customers.permissions import CustomerAccessPermission
from apps.customers.serializers import CustomerSerializer


@extend_schema_view(
    list=extend_schema(summary="List customers"),
    retrieve=extend_schema(summary="Retrieve a customer"),
    create=extend_schema(summary="Create a customer"),
    partial_update=extend_schema(summary="Partially update a customer"),
    destroy=extend_schema(summary="Delete a customer"),
)
class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.all().order_by("-created_at")
    serializer_class = CustomerSerializer
    permission_classes = (CustomerAccessPermission,)
    filter_backends = (filters.SearchFilter, filters.OrderingFilter)
    search_fields = ("name", "email", "company_name")
    ordering_fields = ("created_at", "name")
    ordering = ("-created_at",)
    http_method_names = ("get", "post", "patch", "delete", "head", "options")

    def perform_destroy(self, instance: Customer) -> None:
        try:
            instance.delete()
        except ProtectedError as exc:
            raise serializers.ValidationError(
                {"detail": "Customer cannot be deleted while it has orders."}
            ) from exc
