from django.contrib import admin

from apps.customers.models import Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "email", "phone", "company_name", "created_at")
    list_filter = ("created_at", "updated_at")
    search_fields = ("name", "email", "phone", "company_name")
    readonly_fields = ("created_at", "updated_at")
    ordering = ("-created_at",)
