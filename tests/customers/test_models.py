import pytest
from django.db import IntegrityError, transaction

from apps.customers.models import Customer

pytestmark = pytest.mark.django_db


def test_create_customer() -> None:
    customer = Customer.objects.create(
        name="Alice Johnson",
        email="alice@example.com",
        phone="+1 555 0100",
        company_name="Acme Inc.",
    )

    assert customer.pk is not None
    assert customer.name == "Alice Johnson"
    assert customer.email == "alice@example.com"
    assert customer.phone == "+1 555 0100"
    assert customer.company_name == "Acme Inc."
    assert customer.created_at is not None
    assert customer.updated_at is not None


def test_customer_email_is_unique() -> None:
    Customer.objects.create(name="Alice Johnson", email="alice@example.com")

    with pytest.raises(IntegrityError), transaction.atomic():
        Customer.objects.create(name="Another Alice", email="alice@example.com")
