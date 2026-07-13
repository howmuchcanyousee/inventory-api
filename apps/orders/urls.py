from django.urls import path
from rest_framework.routers import SimpleRouter

from apps.orders.views import OrderItemViewSet, OrderViewSet

router = SimpleRouter()
router.register("", OrderViewSet, basename="order")

order_item_list = OrderItemViewSet.as_view({"post": "create"})
order_item_detail = OrderItemViewSet.as_view(
    {"patch": "partial_update", "delete": "destroy"}
)

urlpatterns = [
    path("<int:order_id>/items/", order_item_list, name="order-item-list"),
    path(
        "<int:order_id>/items/<int:item_id>/",
        order_item_detail,
        name="order-item-detail",
    ),
    *router.urls,
]
