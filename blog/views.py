from django.db.models import (
    F,
)

from django.shortcuts import (
    get_object_or_404,
)

from django_filters import (
    rest_framework as filters,
)

from django_filters.rest_framework import (
    DjangoFilterBackend,
)

from rest_framework.filters import (
    SearchFilter,
)

from rest_framework.generics import (
    CreateAPIView,
    ListAPIView,
    RetrieveAPIView,
)

from rest_framework.permissions import (
    IsAuthenticated,
)

from rest_framework.response import (
    Response,
)

from rest_framework_extensions.cache.mixins import (
    CacheResponseMixin,
)

from common.mixins.responses import (
    BaseResponseMixin,
)

from common.pagination import (
    DefaultCursorPagination,
)

from common.utils.logger import (
    log_blog,
)

from . import (
    custom_permissions,
    serializers,
)

from .key_constructors import (
    PostDetailKeyConstructor,
    PostListKeyConstructor,
    PostCommentListKeyConstructor,
)

from .models import (
    Post,
    Comment,
)


# =========================================================
# Filters
# =========================================================

class PostFilter(
    filters.FilterSet,
):

    category = filters.CharFilter(
        field_name="categories__slug",
    )

    class Meta:
        model = Post

        fields = [
            "category",
        ]


# =========================================================
# Post List
# =========================================================

class PostListAPIView(
    BaseResponseMixin,
    CacheResponseMixin,
    ListAPIView,
):

    list_cache_timeout = (
        60 * 15
    )

    list_cache_key_func = (
        PostListKeyConstructor()
    )

    success_detail = (
        ".پست ها با موفقیت دریافت شدند"
    )

    serializer_class = (
        serializers.PostListSerializer
    )

    pagination_class = (
        DefaultCursorPagination
    )

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
    ]

    filterset_class = PostFilter

    search_fields = [
        "title",
        "content",
    ]

    def get_queryset(self):

        return (
            Post.objects
            .filter(
                is_published=True,
            )
            .select_related(
                "author",
            )
            .order_by(
                "-published_date",
            )
        )

# =========================================================
# Post Detail
# =========================================================


class PostDetailAPIView(
    BaseResponseMixin,
    CacheResponseMixin,
    RetrieveAPIView,
):

    object_cache_timeout = (
        60 * 60 * 2
    )

    object_cache_key_func = (
        PostDetailKeyConstructor()
    )

    success_detail = (
        ".پست با موفقیت دریافت شد"
    )

    serializer_class = (
        serializers.PostDetailSerializer
    )

    lookup_field = "slug"

    # =====================================================
    # Queryset
    # =====================================================

    def get_queryset(self):

        return (
            Post.objects
            .filter(
                is_published=True,
            ).prefetch_related(
                "categories",
            )
        )

    # =====================================================
    # Retrieve
    # =====================================================

    def retrieve(
        self,
        request,
        *args,
        **kwargs,
    ):

        instance = self.get_object()

        Post.objects.filter(
            pk=instance.pk,
        ).update(
            views=F("views") + 1,
        )

        serializer = self.get_serializer(
            instance,
        )

        return Response(
            serializer.data
        )

# =========================================================
# Comment List
# =========================================================


class PostCommentListAPIView(
    BaseResponseMixin,
    CacheResponseMixin,
    ListAPIView,
):

    serializer_class = (
        serializers.PostCommentListSerializer
    )

    pagination_class = (
        DefaultCursorPagination
    )

    success_detail = (
        ".نظرات پست با موفقیت دریافت شدند"
    )

    # =====================================================
    # Cache
    # =====================================================

    object_cache_timeout = (
        60 * 60
    )

    object_cache_key_func = (
        PostCommentListKeyConstructor()
    )

    # =====================================================
    # Queryset
    # =====================================================

    def get_queryset(
        self,
    ):

        return (
            Comment.objects
            .filter(
                post__slug=self.kwargs["slug"],
                status="approved",
            )
            .select_related(
                "author",
                "post",
            )
            .order_by(
                "-created_at",
            )
        )


# =========================================================
# Comment Create
# =========================================================

class CommentCreateAPIView(
    BaseResponseMixin,
    CreateAPIView,
):

    success_detail = (
        ".کامنت با موفقیت ایجاد شد"
    )

    serializer_class = (
        serializers.CommentCreateSerializer
    )

    permission_classes = [
        IsAuthenticated,
        custom_permissions.IsNormalUser,
    ]

    def perform_create(
        self,
        serializer,
    ):

        post = get_object_or_404(
            Post,
            slug=self.kwargs["slug"],
            is_published=True,
        )

        comment = serializer.save(
            author=self.request.user,
            post=post,
        )

        log_blog(
            event="COMMENT_CREATED",
            request=self.request,
            user=self.request.user,
            object_id=comment.pk,
            object_repr=str(comment),
        )
