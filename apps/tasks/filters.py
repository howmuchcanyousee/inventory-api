import django_filters

from apps.tasks.models import Task


class TaskFilter(django_filters.FilterSet):
    class Meta:
        model = Task
        fields = ("status", "priority", "assigned_to", "customer", "order")
