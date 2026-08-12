from django.shortcuts import get_object_or_404

from django.db.models import (
    Prefetch,
    Avg,
    Count,
    Q,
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
    ListAPIView,
    ListCreateAPIView,
    CreateAPIView,
    RetrieveAPIView,
)

from rest_framework.permissions import (
    IsAuthenticated,
)

from rest_framework.exceptions import (
    ValidationError,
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

from . import (
    custom_permissions,
    serializers,
)

from .key_constructors import (
    ProductDetailKeyConstructor,
    ProductListKeyConstructor,
    ProductReviewListKeyConstructor,
    ProductQuestionListKeyConstructor,
)

from .models import (
    Product,
    ProductImage,
    ProductReview,
    ProductQuestion
)


# =========================================================
# Filters
# =========================================================

class ProductFilter(
    filters.FilterSet,
):

    category = filters.CharFilter(
        field_name="categories__slug",
    )

    class Meta:

        model = Product

        fields = [
            "category",
        ]


# =========================================================
# Product List
# =========================================================

class ProductListAPIView(
    BaseResponseMixin,
    CacheResponseMixin,
    ListAPIView,
):

    list_cache_timeout = 60 * 15

    list_cache_key_func = (
        ProductListKeyConstructor()
    )

    success_detail = (
        ".محصولات با موفقیت دریافت شدند"
    )

    serializer_class = (
        serializers.ProductListSerializer
    )

    pagination_class = (
        DefaultCursorPagination
    )

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
    ]

    filterset_class = (
        ProductFilter
    )

    search_fields = [
        "title",
        "short_description",
        "description",
    ]

    # =====================================================
    # Queryset
    # =====================================================

    def get_queryset(self):

        return (
            Product.objects
            .filter(
                is_active=True,
            )
            .prefetch_related(
                Prefetch(
                    "images",
                    queryset=(
                        ProductImage.objects
                        .filter(
                            is_primary=True,
                        )
                    ),
                ),
            )
            .order_by(
                "-created_date",
            )
        )

# =========================================================
# Product Detail
# =========================================================


class ProductDetailAPIView(
    BaseResponseMixin,
    CacheResponseMixin,
    RetrieveAPIView,
):

    object_cache_timeout = (
        60 * 60 * 2
    )

    object_cache_key_func = (
        ProductDetailKeyConstructor()
    )

    success_detail = (
        ".محصول با موفقیت دریافت شد"
    )

    serializer_class = (
        serializers.ProductDetailSerializer
    )

    lookup_field = "slug"

    # =====================================================
    # Queryset
    # =====================================================

    def get_queryset(self):

        return (
            Product.objects
            .filter(
                is_active=True,
            )
            .annotate(
                average_rating=Avg(
                    "reviews__rating",
                    filter=Q(
                        reviews__is_approved=True,
                    ),
                ),
                reviews_count=Count(
                    "reviews",
                    filter=Q(
                        reviews__is_approved=True,
                    ),
                ),
            )
            .prefetch_related(
                "images",
                "categories",
                "options__values",
                "variants__option_values__option",
            )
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
