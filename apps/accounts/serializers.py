from django.contrib.auth import get_user_model
from rest_framework import serializers


class CurrentUserSerializer(serializers.ModelSerializer):
    roles = serializers.SlugRelatedField(
        source="groups",
        slug_field="name",
        many=True,
        read_only=True,
    )

    class Meta:
        model = get_user_model()
        fields = ("id", "username", "email", "first_name", "last_name", "roles")
        read_only_fields = fields
