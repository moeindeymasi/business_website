from django.shortcuts import (
    get_object_or_404,
)

from django.db.models import (
    Count,
)

from rest_framework.generics import (
    ListAPIView,
    ListCreateAPIView,
    CreateAPIView,
)

from rest_framework.permissions import (
    IsAuthenticated,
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

from .. import (
    serializers,
)

from ..key_constructors import (
    ProductReviewListKeyConstructor,
    ProductQuestionListKeyConstructor,
)

from ..models import (
    Product,
    ProductReview,
    ProductQuestion
)


# =========================================================
# Product Review List
# =========================================================

class ProductReviewListAPIView(
    BaseResponseMixin,
    CacheResponseMixin,
    ListAPIView,
):

    serializer_class = (
        serializers.ProductReviewSerializer
    )

    pagination_class = (
        DefaultCursorPagination
    )

    success_detail = (
        ".نظرات محصول با موفقیت دریافت شدند"
    )

    # =====================================================
    # Cache
    # =====================================================

    object_cache_timeout = (
        60 * 60
    )

    object_cache_key_func = (
        ProductReviewListKeyConstructor()
    )

    # =====================================================
    # Queryset
    # =====================================================

    def get_queryset(
        self,
    ):

        return (
            ProductReview.objects
            .filter(
                product__slug=self.kwargs[
                    "slug"
                ],
                is_approved=True,
            )
            .select_related(
                "user",
                "product",
            )
            .order_by(
                "-created_at"
            )
        )


# =========================================================
# Product Review Create
# =========================================================

class ProductReviewCreateAPIView(
    BaseResponseMixin,
    ListCreateAPIView,
):

    serializer_class = (
        serializers.ProductReviewSerializer
    )

    permission_classes = [
        IsAuthenticated,
    ]

    success_detail = (
        ".نظر شما با موفقیت ثبت شد و پس از تایید نمایش داده می‌شود"
    )

    def get_product(
        self,
    ):

        return get_object_or_404(
            Product,
            slug=self.kwargs["slug"],
            is_active=True,
        )

    def get_serializer_context(
        self,
    ):

        context = super().get_serializer_context()

        context["product"] = self.get_product()

        return context

    def get_queryset(
        self,
    ):

        return ProductReview.objects.none()

    def perform_create(
        self,
        serializer,
    ):

        serializer.save(
            product=self.get_product(),
            user=self.request.user,
        )

# =========================================================
# Product Question List
# =========================================================


class ProductQuestionListAPIView(
    BaseResponseMixin,
    CacheResponseMixin,
    ListAPIView,
):

    serializer_class = (
        serializers.ProductQuestionListSerializer
    )

    pagination_class = (
        DefaultCursorPagination
    )

    success_detail = (
        ".سؤالات محصول با موفقیت دریافت شدند"
    )

    # =====================================================
    # Cache
    # =====================================================

    list_cache_timeout = (
        60 * 60
    )

    list_cache_key_func = (
        ProductQuestionListKeyConstructor()
    )

    # =====================================================
    # Queryset
    # =====================================================

    def get_queryset(
        self,
    ):

        return (
            ProductQuestion.objects
            .filter(
                product__slug=self.kwargs[
                    "slug"
                ],
                product__is_active=True,
            )
            .select_related(
                "product",
                "user",
            )
            .annotate(
                replies_count=Count(
                    "replies",
                ),
            )
            .order_by(
                "-created_at",
            )
        )

# =========================================================
# Product Question Create
# =========================================================


class ProductQuestionCreateAPIView(
    BaseResponseMixin,
    CreateAPIView,
):

    serializer_class = (
        serializers.ProductQuestionCreateSerializer
    )

    permission_classes = [
        IsAuthenticated,
    ]

    success_detail = (
        ".سؤال محصول با موفقیت ثبت شد"
    )

    def perform_create(
        self,
        serializer,
    ):

        product = get_object_or_404(
            Product,
            slug=self.kwargs["slug"],
            is_active=True,
        )

        serializer.save(
            product=product,
            user=self.request.user,
        )

# =========================================================
# Product Question Reply Create
# =========================================================


class ProductQuestionReplyCreateAPIView(
    BaseResponseMixin,
    CreateAPIView,
):

    serializer_class = (
        serializers.ProductQuestionReplyCreateSerializer
    )

    permission_classes = [
        IsAuthenticated,
    ]

    success_detail = (
        ".پاسخ سؤال محصول با موفقیت ثبت شد"
    )

    def perform_create(
        self,
        serializer,
    ):

        question = get_object_or_404(
            ProductQuestion,
            pk=self.kwargs["pk"],
            product__is_active=True,
        )

        serializer.save(
            question=question,
            sender=self.request.user,
        )
