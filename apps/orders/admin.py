from django import forms
from django.contrib import admin

from apps.orders.models import Order, OrderItem


class OrderItemAdminForm(forms.ModelForm):
    class Meta:
        model = OrderItem
        fields = "__all__"

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields["product"].disabled = True

    def clean(self) -> dict:
        cleaned_data = super().clean()
        order = cleaned_data.get("order")
        if order is not None and not order.can_edit:
            raise forms.ValidationError("Cancelled orders cannot be modified.")
        return cleaned_data


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    form = OrderItemAdminForm
    extra = 0
    fields = ("product", "quantity", "unit_price", "total_price", "created_at")
    readonly_fields = ("unit_price", "total_price", "created_at", "updated_at")

    def has_add_permission(self, request, obj=None) -> bool:
        return bool(
            (obj is None or obj.can_edit) and super().has_add_permission(request, obj)
        )

    def has_change_permission(self, request, obj=None) -> bool:
        return bool(
            (obj is None or obj.can_edit)
            and super().has_change_permission(request, obj)
        )

    def has_delete_permission(self, request, obj=None) -> bool:
        return bool(
            (obj is None or obj.can_edit)
            and super().has_delete_permission(request, obj)
        )


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    actions = None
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

    def has_change_permission(self, request, obj=None) -> bool:
        return bool(
            (obj is None or obj.can_edit)
            and super().has_change_permission(request, obj)
        )

    def has_delete_permission(self, request, obj=None) -> bool:
        return bool(
            (obj is None or obj.can_delete)
            and super().has_delete_permission(request, obj)
        )


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    actions = None
    form = OrderItemAdminForm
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

    def has_change_permission(self, request, obj=None) -> bool:
        return bool(
            (obj is None or obj.order.can_edit)
            and super().has_change_permission(request, obj)
        )

    def has_delete_permission(self, request, obj=None) -> bool:
        return bool(
            (obj is None or obj.order.can_edit)
            and super().has_delete_permission(request, obj)
        )
