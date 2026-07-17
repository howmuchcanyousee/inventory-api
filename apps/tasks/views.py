from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import filters, viewsets

from apps.tasks.filters import TaskFilter
from apps.tasks.models import Task
from apps.tasks.permissions import TaskAccessPermission
from apps.tasks.serializers import TaskSerializer


@extend_schema_view(
    list=extend_schema(summary="List tasks"),
    retrieve=extend_schema(summary="Retrieve a task"),
    create=extend_schema(summary="Create a task"),
    partial_update=extend_schema(summary="Partially update a task"),
    destroy=extend_schema(summary="Delete a task"),
)
class TaskViewSet(viewsets.ModelViewSet):
    queryset = (
        Task.objects.select_related("assigned_to", "customer", "order")
        .all()
        .order_by("-created_at")
    )
    serializer_class = TaskSerializer
    permission_classes = (TaskAccessPermission,)
    filter_backends = (
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    )
    filterset_class = TaskFilter
    search_fields = ("title", "description")
    ordering_fields = ("due_date", "created_at")
    ordering = ("-created_at",)
    http_method_names = ("get", "post", "patch", "delete", "head", "options")
