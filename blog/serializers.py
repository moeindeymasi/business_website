from rest_framework import serializers
from .models import Post, Comment


class PostListSerializer(serializers.ModelSerializer):
    url = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = (
            "id",
            "title",
            "slug",
            "image",
            "short_content",
            "published_date",
            "url",
        )

    def get_url(self, obj):
        request = self.context.get('request')
        return request.build_absolute_uri(obj.get_absolute_url())


class CommentSerializer(serializers.ModelSerializer):

    author = serializers.StringRelatedField()

    class Meta:
        model = Comment
        fields = (
            "id",
            "author",
            "content",
            "created_date",
        )


class PostDetailSerializer(serializers.ModelSerializer):

    comments = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = (
            "id",
            "title",
            "image",
            "content",
            "published_date",
            "comments",
        )

    def get_comments(self, obj):
        comments = obj.comments.filter(
            status="approved"
        )

        return CommentSerializer(
            comments,
            many=True
        ).data


class CommentCreateSerializer(serializers.ModelSerializer):

    class Meta:
        model = Comment
        fields = (
            "content",
        )
