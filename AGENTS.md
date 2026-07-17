# AGENTS.md

## Project context

This is a portfolio backend project: Mini CRM / Inventory API.

The goal is to show Django REST Framework skills for a Junior Python Backend Developer position.

The project should look like a real backend service, not like a tutorial.

## Main stack

- Python 3.12
- Django
- Django REST Framework
- PostgreSQL
- Docker Compose
- pytest
- pytest-django
- ruff
- drf-spectacular
- Simple JWT

## Product idea

Mini CRM / Inventory API is a backend service for managing customers, products, orders and internal tasks.

Core entities:

- Customer
- Product
- Order
- OrderItem
- Task

## Coding rules

- Do not put all code in one file.
- Keep models, serializers, views, permissions, filters and tests separated.
- Use type hints where reasonable.
- Use Django and DRF conventions.
- Do not store secrets in code.
- Read settings from environment variables.
- Do not add new dependencies without explaining why.
- Do not rewrite existing architecture without a clear reason.
- Prefer simple readable code over clever abstractions.
- Avoid overengineering.
- Code should be understandable during an interview.

## Suggested structure

config/
  settings.py
  urls.py
  wsgi.py
  asgi.py

apps/
  accounts/
  customers/
  products/
  orders/
  tasks/

tests/

## Business rules

Customer:
- name
- email
- phone
- company_name
- created_at
- updated_at

Product:
- name
- sku
- description
- price
- stock_quantity
- is_active
- created_at
- updated_at

Order:
- customer
- status
- total_amount
- created_by
- created_at
- updated_at

Order statuses:
- draft
- confirmed
- paid
- shipped
- cancelled

OrderItem:
- order
- product
- quantity
- unit_price
- total_price

Task:
- title
- description
- status
- priority
- assigned_to
- customer
- order
- due_date
- created_at
- updated_at

Task statuses:
- todo
- in_progress
- done
- cancelled

Task priorities:
- low
- normal
- high

## Before finishing a task

After making code changes:
- run ruff if available;
- run tests if available;
- check that imports are valid;
- explain which files were changed;
- explain how to run the project.

## Style

This is a portfolio project. Keep code clean, practical and close to real Django/DRF development.
