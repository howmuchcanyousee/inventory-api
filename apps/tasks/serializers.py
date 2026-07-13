from rest_framework import serializers

from apps.tasks.models import Task


class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = (
            "id",
            "title",
            "description",
            "status",
            "priority",
            "assigned_to",
            "customer",
            "order",
            "due_date",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def validate(self, attrs: dict) -> dict:
        if self.instance and self.instance.status == Task.Status.CANCELLED:
            changed_fields = set(attrs)
            if changed_fields - {"status"}:
                raise serializers.ValidationError(
                    "Only status can be changed for a cancelled task."
                )
        return attrs
