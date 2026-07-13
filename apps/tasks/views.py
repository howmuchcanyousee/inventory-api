from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, viewsets

from apps.tasks.filters import TaskFilter
from apps.tasks.models import Task
from apps.tasks.permissions import TaskAccessPermission
from apps.tasks.serializers import TaskSerializer


class TaskViewSet(viewsets.ModelViewSet):
    queryset = (
        Task.objects.select_related("assigned_to", "customer", "order")
        .all()
        .order_by("-created_at")
    )
    serializer_class = TaskSerializer
    permission_classes = (TaskAccessPermission,)
    filter_backends = (DjangoFilterBackend, filters.SearchFilter)
    filterset_class = TaskFilter
    search_fields = ("title", "description")
    http_method_names = ("get", "post", "patch", "delete", "head", "options")
