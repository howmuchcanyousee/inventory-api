from django.contrib import admin

from apps.orders.models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    fields = ("product", "quantity", "unit_price", "total_price", "created_at")
    readonly_fields = ("unit_price", "total_price", "created_at", "updated_at")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "customer",
        "status",
        "total_amount",
        "created_by",
        "created_at",
    )
    list_filter = ("status", "created_at")
    search_fields = (
        "customer__name",
        "customer__email",
        "created_by__username",
        "created_by__email",
    )
    ordering = ("-created_at",)
    readonly_fields = ("total_amount", "created_at", "updated_at")
    list_select_related = ("customer", "created_by")
    inlines = (OrderItemInline,)


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "order",
        "product",
        "quantity",
        "unit_price",
        "total_price",
        "created_at",
    )
    list_filter = ("created_at", "updated_at")
    search_fields = (
        "product__name",
        "product__sku",
        "order__customer__name",
        "order__customer__email",
    )
    ordering = ("-created_at",)
    readonly_fields = ("unit_price", "total_price", "created_at", "updated_at")
    list_select_related = ("order", "product")
