from datetime import UTC, datetime

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status

from apps.tasks.models import Task

pytestmark = pytest.mark.django_db


def create_task(
    *,
    title: str = "Call customer",
    status: str = Task.Status.TODO,
    priority: str = Task.Priority.NORMAL,
) -> Task:
    return Task.objects.create(title=title, status=status, priority=priority)


def test_create_task(manager_client) -> None:
    response = manager_client.post(
        reverse("task-list"),
        {
            "title": "Call customer",
            "description": "Discuss the new order",
            "due_date": "2026-08-01T12:00:00Z",
        },
        format="json",
    )

    assert response.status_code == status.HTTP_201_CREATED
    assert response.json()["status"] == Task.Status.TODO
    assert response.json()["priority"] == Task.Priority.NORMAL
    assert response.json()["assigned_to"] is None
    assert Task.objects.filter(title="Call customer").exists()


def test_task_title_is_required(manager_client) -> None:
    response = manager_client.post(reverse("task-list"), {}, format="json")

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "title" in response.json()


def test_list_tasks(authenticated_client) -> None:
    create_task()
    create_task(title="Prepare invoice")

    response = authenticated_client.get(reverse("task-list"))

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["count"] == 2
    assert len(response.json()["results"]) == 2


def test_filter_tasks_by_status(authenticated_client) -> None:
    create_task()
    done_task = create_task(title="Completed call", status=Task.Status.DONE)

    response = authenticated_client.get(
        reverse("task-list"),
        {"status": Task.Status.DONE},
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["count"] == 1
    assert response.json()["results"][0]["id"] == done_task.pk


def test_filter_tasks_by_priority(authenticated_client) -> None:
    create_task()
    urgent_task = create_task(title="Urgent call", priority=Task.Priority.HIGH)

    response = authenticated_client.get(
        reverse("task-list"),
        {"priority": Task.Priority.HIGH},
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["count"] == 1
    assert response.json()["results"][0]["id"] == urgent_task.pk


def test_filter_tasks_by_assigned_to(authenticated_client, user) -> None:
    assigned_task = Task.objects.create(title="Assigned task", assigned_to=user)
    create_task(title="Unassigned task")

    response = authenticated_client.get(
        reverse("task-list"),
        {"assigned_to": user.pk},
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["count"] == 1
    assert response.json()["results"][0]["id"] == assigned_task.pk


def test_order_tasks_by_due_date(authenticated_client) -> None:
    later_task = Task.objects.create(
        title="Later task",
        due_date=datetime(2026, 8, 15, tzinfo=UTC),
    )
    earlier_task = Task.objects.create(
        title="Earlier task",
        due_date=datetime(2026, 8, 1, tzinfo=UTC),
    )

    response = authenticated_client.get(
        reverse("task-list"),
        {"ordering": "due_date"},
    )

    assert response.status_code == status.HTTP_200_OK
    assert [task["id"] for task in response.json()["results"]] == [
        earlier_task.pk,
        later_task.pk,
    ]


def test_assign_task_to_user(manager_client) -> None:
    task = create_task()
    assignee = get_user_model().objects.create_user(username="employee")

    response = manager_client.patch(
        reverse("task-detail", args=[task.pk]),
        {"assigned_to": assignee.pk},
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    task.refresh_from_db()
    assert task.assigned_to == assignee


def test_link_task_to_customer(manager_client, customer) -> None:
    task = create_task()

    response = manager_client.patch(
        reverse("task-detail", args=[task.pk]),
        {"customer": customer.pk},
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    task.refresh_from_db()
    assert task.customer == customer


def test_link_task_to_order(manager_client, order) -> None:
    task = create_task()

    response = manager_client.patch(
        reverse("task-detail", args=[task.pk]),
        {"order": order.pk},
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    task.refresh_from_db()
    assert task.order == order


def test_patch_task_status(manager_client, task) -> None:
    response = manager_client.patch(
        reverse("task-detail", args=[task.pk]),
        {"status": Task.Status.IN_PROGRESS},
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    task.refresh_from_db()
    assert task.status == Task.Status.IN_PROGRESS


def test_done_task_can_be_edited_without_changing_status(manager_client) -> None:
    task = create_task(status=Task.Status.DONE)

    response = manager_client.patch(
        reverse("task-detail", args=[task.pk]),
        {"description": "Add completion notes"},
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    task.refresh_from_db()
    assert task.description == "Add completion notes"
    assert task.status == Task.Status.DONE


def test_cancelled_task_cannot_be_edited(manager_client) -> None:
    task = create_task(status=Task.Status.CANCELLED)

    response = manager_client.patch(
        reverse("task-detail", args=[task.pk]),
        {"title": "Changed title"},
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    task.refresh_from_db()
    assert task.title == "Call customer"


def test_cancelled_task_can_be_restored_with_status_patch(manager_client) -> None:
    task = create_task(status=Task.Status.CANCELLED)

    response = manager_client.patch(
        reverse("task-detail", args=[task.pk]),
        {"status": Task.Status.TODO},
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    task.refresh_from_db()
    assert task.status == Task.Status.TODO


def test_search_tasks(authenticated_client) -> None:
    create_task(title="Call customer")
    create_task(title="Prepare invoice")

    response = authenticated_client.get(reverse("task-list"), {"search": "invoice"})

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["count"] == 1
    assert response.json()["results"][0]["title"] == "Prepare invoice"


def test_delete_task(admin_client, task) -> None:
    response = admin_client.delete(reverse("task-detail", args=[task.pk]))

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert not Task.objects.filter(pk=task.pk).exists()


def test_unauthenticated_user_cannot_access_tasks(api_client) -> None:
    response = api_client.get(reverse("task-list"))

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
