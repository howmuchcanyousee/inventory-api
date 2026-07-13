import django_filters

from apps.orders.models import Order


class OrderFilter(django_filters.FilterSet):
    created_at = django_filters.IsoDateTimeFromToRangeFilter()

    class Meta:
        model = Order
        fields = ("status", "customer", "created_at")
