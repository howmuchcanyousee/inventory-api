from django.contrib import admin

from apps.tasks.models import Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "status",
        "priority",
        "assigned_to",
        "customer",
        "order",
        "due_date",
        "updated_at",
    )
    list_filter = ("status", "priority", "due_date", "created_at")
    search_fields = (
        "title",
        "description",
        "assigned_to__username",
        "assigned_to__email",
        "customer__name",
        "customer__email",
    )
    ordering = ("-created_at",)
    readonly_fields = ("created_at", "updated_at")
    list_select_related = ("assigned_to", "customer", "order")
