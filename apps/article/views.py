from django.core.cache import cache
from django.shortcuts import get_object_or_404

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.permissions import (
    AllowAny,
    IsAuthenticated,
)
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from apps.article.models import Article
from apps.article.permissions import ArticleOwnerPermission
from apps.article.serializers import ArticleSerializer


class ArticleViewSet(ModelViewSet):
    serializer_class = ArticleSerializer

    def get_queryset(self):
        if self.request.user.is_authenticated:
            return Article.objects.all().prefetch_related("tags")

        return Article.objects.filter(
            is_published=True
        ).prefetch_related("tags")

    def get_permissions(self):
        if self.action in [
            "list",
            "retrieve",
            "published_articles",
        ]:
            return [AllowAny()]

        if self.action == "publish":
            return [
                IsAuthenticated(),
                ArticleOwnerPermission(),
            ]

        return [
            IsAuthenticated(),
            ArticleOwnerPermission(),
        ]

    def perform_create(self, serializer):
        serializer.save(
            author=self.request.user
        )

    def perform_update(self, serializer):
        serializer.save()

        article = serializer.instance

        cache.delete(
            f"article:{article.id}"
        )

    def perform_destroy(self, instance):
        cache.delete(
            f"article:{instance.id}"
        )

        instance.delete()

    def retrieve(self, request, *args, **kwargs):
        article = self.get_object()

        cache_key = f"article:{article.id}"

        cached_data = cache.get(cache_key)

        if cached_data is not None:
            return Response(cached_data)

        serializer = self.get_serializer(article)

        cache.set(
            cache_key,
            serializer.data,
            timeout=60 * 5,
        )

        return Response(serializer.data)

    @action(
        detail=True,
        methods=["post"],
        permission_classes=[
            IsAuthenticated,
            ArticleOwnerPermission,
        ],
    )
    def publish(self, request, pk=None):
        article = self.get_object()

        article.is_published = True
        article.save(
            update_fields=[
                "is_published",
                "updated_at",
            ]
        )

        cache.delete(
            f"article:{article.id}"
        )

        return Response(
            {
                "detail": "Article published successfully."
            },
            status=status.HTTP_200_OK,
        )

    @action(
        detail=False,
        methods=["get"],
        url_path="published-articles",
        permission_classes=[AllowAny],
    )
    def published_articles(self, request):
        articles = Article.objects.filter(
            is_published=True
        ).prefetch_related("tags")

        serializer = self.get_serializer(
            articles,
            many=True,
        )

        return Response(serializer.data)