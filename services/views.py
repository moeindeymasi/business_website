from django.db.models import (
    Prefetch,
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

from . import (
    serializers,
)

from .key_constructors import (
    ServiceDetailKeyConstructor,
    ServiceListKeyConstructor,
)

from .models import (
    Service,
    ServiceImage,
)


# =========================================================
# Filters
# =========================================================

class ServiceFilter(
    filters.FilterSet,
):

    category = filters.CharFilter(
        field_name="categories__slug",
    )

    class Meta:

        model = Service

        fields = [
            "category",
        ]


# =========================================================
# Service List
# =========================================================

class ServiceListAPIView(
    BaseResponseMixin,
    CacheResponseMixin,
    ListAPIView,
):

    list_cache_timeout = 60 * 15

    list_cache_key_func = (
        ServiceListKeyConstructor()
    )

    success_detail = (
        ".سرویس ها با موفقیت دریافت شدند"
    )

    serializer_class = (
        serializers.ServiceListSerializer
    )

    pagination_class = (
        DefaultCursorPagination
    )

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
    ]

    filterset_class = (
        ServiceFilter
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
            Service.objects
            .filter(
                is_active=True,
            )
            .prefetch_related(
                Prefetch(
                    "images",
                    queryset=(
                        ServiceImage.objects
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
# Service Detail
# =========================================================

class ServiceDetailAPIView(
    BaseResponseMixin,
    CacheResponseMixin,
    RetrieveAPIView,
):

    object_cache_timeout = (
        60 * 60 * 2
    )

    object_cache_key_func = (
        ServiceDetailKeyConstructor()
    )

    success_detail = (
        ".سرویس با موفقیت دریافت شد"
    )

    serializer_class = (
        serializers.ServiceDetailSerializer
    )

    lookup_field = "slug"

    # =====================================================
    # Queryset
    # =====================================================

    def get_queryset(self):

        return (
            Service.objects
            .filter(
                is_active=True,
            )
            .prefetch_related(
                "images",
                "categories",
            )
        )
