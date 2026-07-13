from decimal import Decimal

import pytest
from django.db import IntegrityError, transaction

from apps.products.models import Product

pytestmark = pytest.mark.django_db


def test_create_product() -> None:
    product = Product.objects.create(
        name="Wireless Mouse",
        sku="MOUSE-001",
        description="Ergonomic wireless mouse",
        price=Decimal("49.90"),
        stock_quantity=25,
    )

    assert product.pk is not None
    assert product.name == "Wireless Mouse"
    assert product.sku == "MOUSE-001"
    assert product.description == "Ergonomic wireless mouse"
    assert product.price == Decimal("49.90")
    assert product.stock_quantity == 25
    assert product.is_active is True
    assert product.created_at is not None
    assert product.updated_at is not None


def test_product_sku_is_unique() -> None:
    Product.objects.create(
        name="Wireless Mouse",
        sku="MOUSE-001",
        price=Decimal("49.90"),
        stock_quantity=25,
    )

    with pytest.raises(IntegrityError), transaction.atomic():
        Product.objects.create(
            name="Another Mouse",
            sku="MOUSE-001",
            price=Decimal("39.90"),
            stock_quantity=10,
        )


def test_product_price_cannot_be_negative() -> None:
    with pytest.raises(IntegrityError), transaction.atomic():
        Product.objects.create(
            name="Invalid Product",
            sku="INVALID-PRICE",
            price=Decimal("-0.01"),
            stock_quantity=1,
        )


def test_product_stock_quantity_cannot_be_negative() -> None:
    with pytest.raises(IntegrityError), transaction.atomic():
        Product.objects.create(
            name="Invalid Product",
            sku="INVALID-STOCK",
            price=Decimal("10.00"),
            stock_quantity=-1,
        )
