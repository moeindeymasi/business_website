from rest_framework import (
    serializers
)

from .models import (
    Comment,
    Post,
)


# =========================================================
# Post List
# =========================================================

class PostListSerializer(
    serializers.ModelSerializer,
):
    author = serializers.StringRelatedField()

    url = serializers.SerializerMethodField()

    class Meta:
        model = Post

        fields = (
            "id",
            "author",
            "title",
            "slug",
            "image",
            "short_content",
            "published_date",
            "url",
        )

    # =====================================================
    # URL
    # =====================================================

    def get_url(
        self,
        obj,
    ):

        request = self.context.get(
            "request"
        )

        return request.build_absolute_uri(
            obj.get_absolute_url()
        )


# =========================================================
# Comment List
# =========================================================

class PostCommentListSerializer(
    serializers.ModelSerializer,
):

    author = serializers.StringRelatedField()

    class Meta:
        model = Comment

        fields = (
            "id",
            "author",
            "content",
            "created_date",
        )

# =========================================================
# Post Detail
# =========================================================


class PostDetailSerializer(
    serializers.ModelSerializer,
):

    class Meta:

        model = Post

        fields = (
            "id",
            "title",
            "image",
            "categories",
            "content",
            "published_date",
        )


# =========================================================
# Comment Create
# =========================================================

class CommentCreateSerializer(
    serializers.ModelSerializer,
):

    class Meta:
        model = Comment

        fields = (
            "content",
        )
