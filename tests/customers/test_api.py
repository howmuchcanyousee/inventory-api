import pytest
from django.urls import reverse
from rest_framework import status

from apps.customers.models import Customer

pytestmark = pytest.mark.django_db


def create_customer(
    *,
    name: str = "Alice Johnson",
    email: str = "alice@example.com",
    company_name: str = "Acme Inc.",
) -> Customer:
    return Customer.objects.create(
        name=name,
        email=email,
        company_name=company_name,
    )


def test_create_customer(manager_client) -> None:
    payload = {
        "name": "Alice Johnson",
        "email": "alice@example.com",
        "phone": "+1 555 0100",
        "company_name": "Acme Inc.",
    }

    response = manager_client.post(reverse("customer-list"), payload, format="json")

    assert response.status_code == status.HTTP_201_CREATED
    assert response.json()["email"] == payload["email"]
    assert Customer.objects.filter(email=payload["email"]).exists()


def test_unauthenticated_user_cannot_create_customer(api_client) -> None:
    response = api_client.post(
        reverse("customer-list"),
        {"name": "Alice Johnson", "email": "alice@example.com"},
        format="json",
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_list_customers(authenticated_client) -> None:
    create_customer()
    create_customer(name="Bob Smith", email="bob@example.com")

    response = authenticated_client.get(reverse("customer-list"))

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["count"] == 2
    assert len(response.json()["results"]) == 2


def test_retrieve_customer(authenticated_client, customer) -> None:
    response = authenticated_client.get(reverse("customer-detail", args=[customer.pk]))

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["id"] == customer.pk
    assert response.json()["email"] == customer.email


def test_search_customers(authenticated_client) -> None:
    create_customer()
    create_customer(
        name="Bob Smith",
        email="bob@example.com",
        company_name="Beta LLC",
    )

    response = authenticated_client.get(reverse("customer-list"), {"search": "Beta"})

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["count"] == 1
    assert response.json()["results"][0]["email"] == "bob@example.com"


def test_order_customers_by_name(authenticated_client) -> None:
    create_customer(name="Zoe Adams", email="zoe@example.com")
    create_customer(name="Alice Brown", email="alice.brown@example.com")

    response = authenticated_client.get(
        reverse("customer-list"),
        {"ordering": "name"},
    )

    assert response.status_code == status.HTTP_200_OK
    assert [customer["name"] for customer in response.json()["results"]] == [
        "Alice Brown",
        "Zoe Adams",
    ]


def test_patch_customer(manager_client, customer) -> None:
    response = manager_client.patch(
        reverse("customer-detail", args=[customer.pk]),
        {"company_name": "Updated Company"},
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    customer.refresh_from_db()
    assert customer.company_name == "Updated Company"


def test_authenticated_user_cannot_patch_customer(
    authenticated_client,
    customer,
) -> None:
    response = authenticated_client.patch(
        reverse("customer-detail", args=[customer.pk]),
        {"company_name": "Forbidden update"},
        format="json",
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN
    customer.refresh_from_db()
    assert customer.company_name == "Acme Inc."


def test_delete_customer(admin_client, customer) -> None:
    response = admin_client.delete(reverse("customer-detail", args=[customer.pk]))

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert not Customer.objects.filter(pk=customer.pk).exists()


def test_customer_with_orders_cannot_be_deleted(admin_client, order) -> None:
    response = admin_client.delete(reverse("customer-detail", args=[order.customer_id]))

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert Customer.objects.filter(pk=order.customer_id).exists()


def test_duplicate_customer_email_returns_bad_request(manager_client) -> None:
    create_customer()

    response = manager_client.post(
        reverse("customer-list"),
        {"name": "Another Alice", "email": "alice@example.com"},
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "email" in response.json()
