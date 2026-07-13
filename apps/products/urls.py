from rest_framework.routers import SimpleRouter

from apps.products.views import ProductViewSet

router = SimpleRouter()
router.register("", ProductViewSet, basename="product")

urlpatterns = router.urls
