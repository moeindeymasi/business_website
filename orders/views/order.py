from rest_framework import (
    generics,
)
from rest_framework.permissions import (
    IsAuthenticated,
)

from ..models import (
    Order,
)

from common.mixins.responses import (
    BaseResponseMixin,
)

from ..serializers import (
    OrderDetailSerializer,
    OrderListSerializer,
)


# =========================================================
# Order List
# =========================================================


class OrderListAPIView(
    BaseResponseMixin,
    generics.ListAPIView,
):

    success_detail = (
        "سفارشات با موفقیت دریافت شدند."
    )

    permission_classes = [
        IsAuthenticated,
    ]

    serializer_class = OrderListSerializer

    def get_queryset(
        self,
    ):

        return (
            Order.objects
            .filter(
                user=self.request.user,
            )
            .order_by(
                "-created_date",
            )
        )


# =========================================================
# Order Detail
# =========================================================


class OrderDetailAPIView(
    BaseResponseMixin,
    generics.RetrieveAPIView,
):

    success_detail = (
        "سفارش با موفقیت دریافت شد."
    )

    permission_classes = [
        IsAuthenticated,
    ]

    serializer_class = OrderDetailSerializer

    lookup_field = "pk"

    def get_queryset(
        self,
    ):

        return (
            Order.objects
            .filter(
                user=self.request.user,
            )
            .select_related(
                "customer_snapshot",
                "address_snapshot",
                "shipping_method_snapshot",
            )
            .prefetch_related(
                "items",
            )
        )
