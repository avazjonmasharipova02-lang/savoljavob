from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("questions", views.QuestionViewSet)
router.register("answers", views.AnswerViewSet, basename="answer")
router.register("tags", views.TagViewSet)

urlpatterns = router.urls
