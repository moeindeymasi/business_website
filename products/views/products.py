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
    RetrieveAPIView,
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
    ProductDetailKeyConstructor,
    ProductListKeyConstructor,
)

from ..models import (
    Product,
    ProductImage,
)

from discounts.services.automatic_discount import (
    AutomaticDiscountService,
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
                "images__option_value",
                "options__values",
                "variants__option_values__option",
            )
        )

    def get_object(self):

        obj = super().get_object()

        AutomaticDiscountService.sync_product(
            obj
        )

        return obj
