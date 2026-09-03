from django.db.models import (
    Prefetch,
)

from rest_framework.generics import (
    GenericAPIView,
    ListAPIView,
)

from rest_framework import (
    status,
)

from rest_framework.permissions import (
    AllowAny,
)

from rest_framework.response import (
    Response,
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

from ..models import (
    Product,
    ProductImage,
)

from ..services.viewed_product import (
    ViewedProductService,
)

from common.utils.logger import (
    log_products,
)

# =========================================================
# Viewed Product List
# =========================================================


class ViewedProductListAPIView(
    BaseResponseMixin,
    ListAPIView,
):

    success_detail = (
        ".محصولات مشاهده شده با موفقیت دریافت شدند"
    )

    serializer_class = (
        serializers.ProductListSerializer
    )

    pagination_class = (
        DefaultCursorPagination
    )

    # =====================================================
    # Queryset
    # =====================================================

    def get_queryset(self):

        return (
            ViewedProductService
            .get_viewed_products(
                request=self.request,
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
        )


# =========================================================
# Product View
# =========================================================


class ProductViewAPIView(
    BaseResponseMixin,
    GenericAPIView,
):

    permission_classes = [
        AllowAny,
    ]

    queryset = (
        Product.objects
        .filter(
            is_active=True,
        )
    )

    lookup_field = "slug"

    # =====================================================
    # Post
    # =====================================================

    def post(
        self,
        request,
        *args,
        **kwargs,
    ):

        product = self.get_object()

        ViewedProductService.record_view(
            request=request,
            product=product,
            logger=log_products,
            log_context={
                "request": request,
                "user": request.user,
            }
        )

        return Response(
            {
                "detail": (
                    "مشاهده محصول ثبت شد."
                ),
            },
            status=(
                status.HTTP_200_OK
            ),
        )
