from rest_framework.routers import SimpleRouter

from apps.tasks.views import TaskViewSet

router = SimpleRouter()
router.register("", TaskViewSet, basename="task")

urlpatterns = router.urls
