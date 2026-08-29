from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.article.views import ArticleViewSet


router = DefaultRouter()

router.register(
    "articles",
    ArticleViewSet,
    basename="article",
)

urlpatterns = [
    path(
        "",
        include(router.urls),
    ),
]