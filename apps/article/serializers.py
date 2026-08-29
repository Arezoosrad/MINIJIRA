from rest_framework import serializers

from apps.article.models import Article, Tag
from apps.users.models import User


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = (
            "id",
            "name",
        )
        read_only_fields = (
            "id",
        )

    def validate_name(self, value):
        value = value.strip()

        if len(value) < 2:
            raise serializers.ValidationError(
                "نام تگ باید حداقل ۲ کاراکتر باشد."
            )

        return value


class MiniAuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            "id",
            "username",
        )


class ArticleSerializer(serializers.ModelSerializer):
    author = MiniAuthorSerializer(read_only=True)

    tags = TagSerializer(
        many=True,
        required=False,
    )

    class Meta:
        model = Article
        fields = (
            "id",
            "title",
            "body",
            "author",
            "tags",
            "is_published",
            "created_at",
            "updated_at",
        )

        read_only_fields = (
            "id",
            "author",
            "created_at",
            "updated_at",
        )

    def validate_title(self, value):
        value = value.strip()

        if len(value) < 3:
            raise serializers.ValidationError(
                "عنوان مقاله باید حداقل ۳ کاراکتر باشد."
            )

        return value

    def validate_body(self, value):
        value = value.strip()

        if len(value) < 10:
            raise serializers.ValidationError(
                "متن مقاله باید حداقل ۱۰ کاراکتر باشد."
            )

        return value

    def validate(self, attrs):
        title = attrs.get("title")
        body = attrs.get("body")

        if title and body:
            if title.lower() not in body.lower():
                raise serializers.ValidationError(
                    "عنوان مقاله باید داخل متن مقاله وجود داشته باشد."
                )

        return attrs

    def _get_tags(self, tags_data):
        tags = []

        for tag_data in tags_data:
            name = tag_data["name"].strip()

            tag, _ = Tag.objects.get_or_create(
                name=name
            )

            tags.append(tag)

        return tags

    def create(self, validated_data):
        tags_data = validated_data.pop("tags", [])

        article = Article.objects.create(
            **validated_data
        )

        tags = self._get_tags(tags_data)

        if tags:
            article.tags.set(tags)

        return article

    def update(self, instance, validated_data):
        tags_data = validated_data.pop("tags", None)

        instance.title = validated_data.get(
            "title",
            instance.title,
        )

        instance.body = validated_data.get(
            "body",
            instance.body,
        )

        instance.is_published = validated_data.get(
            "is_published",
            instance.is_published,
        )

        instance.save()

        if tags_data is not None:
            tags = self._get_tags(tags_data)
            instance.tags.set(tags)

        return instance