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

from .key_constructors import (
    GalleryListKeyConstructor,
)

from .models import (
    GalleryImage,
)

from .serializers import (
    GalleryImageListSerializer,
)


# =========================================================
# Filters
# =========================================================

class GalleryImageFilter(
    filters.FilterSet,
):

    category = filters.CharFilter(
        field_name="categories__slug",
    )

    class Meta:

        model = GalleryImage

        fields = [
            "category",
        ]


# =========================================================
# Gallery Image List
# =========================================================

class GalleryImageListAPIView(
    BaseResponseMixin,
    CacheResponseMixin,
    ListAPIView,
):

    list_cache_timeout = 60 * 15

    list_cache_key_func = (
        GalleryListKeyConstructor()
    )

    success_detail = (
        ".عکس های گالری با موفقیت دریافت شدند"
    )

    serializer_class = (
        GalleryImageListSerializer
    )

    pagination_class = (
        DefaultCursorPagination
    )

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
    ]

    filterset_class = (
        GalleryImageFilter
    )

    search_fields = [
        "alt",
    ]

    # =====================================================
    # Queryset
    # =====================================================

    def get_queryset(self):

        return (
            GalleryImage.objects
            .filter(
                is_active=True,
            )
            .prefetch_related(
                "categories",
            )
            .order_by(
                "-created_date",
            )
        )
