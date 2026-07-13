from rest_framework import filters, viewsets

from apps.customers.models import Customer
from apps.customers.permissions import CustomerAccessPermission
from apps.customers.serializers import CustomerSerializer


class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.all().order_by("-created_at")
    serializer_class = CustomerSerializer
    permission_classes = (CustomerAccessPermission,)
    filter_backends = (filters.SearchFilter,)
    search_fields = ("name", "email", "company_name")
    http_method_names = ("get", "post", "patch", "delete", "head", "options")
