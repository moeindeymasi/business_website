from rest_framework import serializers
from .models import Post, Comment


class PostListSerializer(serializers.ModelSerializer):

    class Meta:
        model = Post
        fields = (
            "id",
            "title",
            "slug",
            "image",
            "short_content",
            "published_date",
        )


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
