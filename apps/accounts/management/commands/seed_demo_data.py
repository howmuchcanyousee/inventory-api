import os
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.accounts.permissions import Role
from apps.customers.models import Customer
from apps.orders.models import Order, OrderItem
from apps.products.models import Product
from apps.tasks.models import Task

DEFAULT_DEMO_PASSWORD = "demo-password-123"
DEMO_USER_PASSWORD_ENV = "DEMO_USER_PASSWORD"

DEMO_USERS = (
    ("manager@example.com", Role.MANAGER, False),
    ("sales@example.com", Role.SALES, False),
    ("admin@example.com", Role.ADMIN, True),
)

DEMO_CUSTOMERS = (
    {
        "name": "Acme Retail",
        "email": "contact@acme-demo.local",
        "phone": "+1 555 0101",
        "company_name": "Acme Retail LLC",
    },
    {
        "name": "Northwind Cafe",
        "email": "owner@northwind-demo.local",
        "phone": "+1 555 0102",
        "company_name": "Northwind Cafe",
    },
    {
        "name": "Bright Office",
        "email": "office@bright-demo.local",
        "phone": "+1 555 0103",
        "company_name": "Bright Office Inc.",
    },
)

DEMO_PRODUCTS = (
    {
        "name": "Business Laptop",
        "sku": "DEMO-LAPTOP-001",
        "description": "Laptop for office work",
        "price": Decimal("1299.00"),
        "stock_quantity": 12,
        "is_active": True,
    },
    {
        "name": "Wireless Mouse",
        "sku": "DEMO-MOUSE-001",
        "description": "Ergonomic wireless mouse",
        "price": Decimal("49.90"),
        "stock_quantity": 40,
        "is_active": True,
    },
    {
        "name": "Mechanical Keyboard",
        "sku": "DEMO-KEYBOARD-001",
        "description": "Mechanical keyboard for daily work",
        "price": Decimal("109.00"),
        "stock_quantity": 20,
        "is_active": True,
    },
)


class Command(BaseCommand):
    help = "Create idempotent local demo data for the Mini CRM API."

    @transaction.atomic
    def handle(self, *args, **options) -> None:
        password = os.getenv(DEMO_USER_PASSWORD_ENV, DEFAULT_DEMO_PASSWORD)
        groups = self._create_groups()
        users = self._create_users(groups, password)
        customers = self._create_customers()
        products = self._create_products()
        orders = self._create_orders(customers, users)
        self._create_order_items(orders, products)
        self._create_tasks(customers, orders, users)

        self.stdout.write(self.style.SUCCESS("Demo data is ready."))

    @staticmethod
    def _create_groups() -> dict[str, Group]:
        groups = {}
        for role_name in (Role.MANAGER, Role.SALES, Role.ADMIN):
            groups[role_name], _ = Group.objects.get_or_create(name=role_name)
        return groups

    @staticmethod
    def _create_users(groups: dict[str, Group], password: str) -> dict[str, object]:
        user_model = get_user_model()
        users = {}
        demo_groups = tuple(groups.values())

        for email, role_name, is_admin in DEMO_USERS:
            user, _ = user_model.objects.update_or_create(
                username=email,
                defaults={
                    "email": email,
                    "is_active": True,
                    "is_staff": is_admin,
                    "is_superuser": is_admin,
                },
            )
            user.set_password(password)
            user.save()
            user.groups.remove(*demo_groups)
            user.groups.add(groups[role_name])
            users[role_name] = user

        return users

    @staticmethod
    def _create_customers() -> dict[str, Customer]:
        customers = {}
        for customer_data in DEMO_CUSTOMERS:
            email = customer_data["email"]
            customer, _ = Customer.objects.update_or_create(
                email=email,
                defaults={
                    key: value for key, value in customer_data.items() if key != "email"
                },
            )
            customers[email] = customer
        return customers

    @staticmethod
    def _create_products() -> dict[str, Product]:
        products = {}
        for product_data in DEMO_PRODUCTS:
            sku = product_data["sku"]
            product, _ = Product.objects.update_or_create(
                sku=sku,
                defaults={
                    key: value for key, value in product_data.items() if key != "sku"
                },
            )
            products[sku] = product
        return products

    @staticmethod
    def _create_orders(
        customers: dict[str, Customer],
        users: dict[str, object],
    ) -> dict[str, Order]:
        order_specs = (
            (
                "draft",
                customers["contact@acme-demo.local"],
                users[Role.MANAGER],
                Order.Status.DRAFT,
            ),
            (
                "confirmed",
                customers["owner@northwind-demo.local"],
                users[Role.SALES],
                Order.Status.CONFIRMED,
            ),
            (
                "paid",
                customers["office@bright-demo.local"],
                users[Role.ADMIN],
                Order.Status.PAID,
            ),
        )
        orders = {}
        for key, customer, created_by, status in order_specs:
            order, _ = Order.objects.get_or_create(
                customer=customer,
                created_by=created_by,
                status=status,
            )
            orders[key] = order
        return orders

    @staticmethod
    def _create_order_items(
        orders: dict[str, Order],
        products: dict[str, Product],
    ) -> None:
        item_specs = (
            (orders["draft"], products["DEMO-LAPTOP-001"], 1),
            (orders["draft"], products["DEMO-MOUSE-001"], 2),
            (orders["confirmed"], products["DEMO-KEYBOARD-001"], 3),
            (orders["paid"], products["DEMO-LAPTOP-001"], 2),
        )

        for order, product, quantity in item_specs:
            item = OrderItem.objects.filter(order=order, product=product).first()
            if item is None:
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=quantity,
                )
            elif item.quantity != quantity:
                item.quantity = quantity
                item.save()

    @staticmethod
    def _create_tasks(
        customers: dict[str, Customer],
        orders: dict[str, Order],
        users: dict[str, object],
    ) -> None:
        now = timezone.now()
        task_specs = (
            {
                "title": "Follow up with Acme Retail",
                "description": "Discuss the draft laptop order.",
                "priority": Task.Priority.HIGH,
                "assigned_to": users[Role.MANAGER],
                "customer": customers["contact@acme-demo.local"],
                "order": orders["draft"],
                "due_date": now + timedelta(days=1),
            },
            {
                "title": "Prepare confirmed order",
                "description": "Confirm stock and delivery details.",
                "status": Task.Status.IN_PROGRESS,
                "assigned_to": users[Role.SALES],
                "customer": customers["owner@northwind-demo.local"],
                "order": orders["confirmed"],
                "due_date": now + timedelta(days=2),
            },
            {
                "title": "Review paid order",
                "description": "Verify payment and customer details.",
                "assigned_to": users[Role.ADMIN],
                "customer": customers["office@bright-demo.local"],
                "order": orders["paid"],
                "due_date": now + timedelta(days=3),
            },
            {
                "title": "Weekly sales meeting",
                "description": "Prepare the weekly pipeline overview.",
                "assigned_to": users[Role.SALES],
                "due_date": now + timedelta(days=4),
            },
        )

        for task_data in task_specs:
            title = task_data["title"]
            Task.objects.update_or_create(
                title=title,
                defaults={
                    key: value for key, value in task_data.items() if key != "title"
                },
            )
