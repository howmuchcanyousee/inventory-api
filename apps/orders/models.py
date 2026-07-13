from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models.functions import Coalesce

from apps.customers.models import Customer
from apps.products.models import Product


class Order(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        CONFIRMED = "confirmed", "Confirmed"
        PAID = "paid", "Paid"
        SHIPPED = "shipped", "Shipped"
        CANCELLED = "cancelled", "Cancelled"

    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name="orders",
    )
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.DRAFT,
    )
    total_amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=Decimal("0.00"),
        editable=False,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_orders",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(total_amount__gte=0),
                name="order_total_amount_gte_zero",
            )
        ]

    @property
    def can_edit(self) -> bool:
        return self.status != self.Status.CANCELLED

    @property
    def can_delete(self) -> bool:
        return self.status not in {self.Status.PAID, self.Status.SHIPPED}

    def recalculate_total(self) -> Decimal:
        total = self.items.aggregate(
            total=Coalesce(
                models.Sum("total_price"),
                models.Value(Decimal("0.00")),
                output_field=models.DecimalField(max_digits=14, decimal_places=2),
            )
        )["total"]
        self.total_amount = total
        self.save(update_fields=("total_amount", "updated_at"))
        return total

    def delete(self, *args, **kwargs):
        if not self.can_delete:
            raise ValidationError("Paid or shipped orders cannot be deleted.")
        return super().delete(*args, **kwargs)

    def __str__(self) -> str:
        return f"Order #{self.pk}"


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="order_items",
    )
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        editable=False,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    total_price = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        editable=False,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(quantity__gt=0),
                name="order_item_quantity_gt_zero",
            ),
            models.CheckConstraint(
                condition=models.Q(unit_price__gte=0),
                name="order_item_unit_price_gte_zero",
            ),
            models.CheckConstraint(
                condition=models.Q(total_price__gte=0),
                name="order_item_total_price_gte_zero",
            ),
        ]

    def save(self, *args, **kwargs) -> None:
        if not self.order.can_edit:
            raise ValidationError("Cancelled orders cannot be modified.")
        if self._state.adding:
            self.unit_price = self.product.price
        self.total_price = self.quantity * self.unit_price
        super().save(*args, **kwargs)
        self.order.recalculate_total()

    def delete(self, *args, **kwargs):
        if not self.order.can_edit:
            raise ValidationError("Cancelled orders cannot be modified.")
        order = self.order
        result = super().delete(*args, **kwargs)
        order.recalculate_total()
        return result

    def __str__(self) -> str:
        return f"{self.product} × {self.quantity}"
