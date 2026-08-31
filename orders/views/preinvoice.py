from rest_framework import (
    generics,
    status,
)

from rest_framework.permissions import (
    IsAuthenticated,
)

from ..models import (
    PreInvoice,
)

from ..serializers.preinvoice import (
    PreInvoiceDetailSerializer,
)

from ..serializers.order import (
    OrderDetailSerializer,
)

from ..services.order_creation import (
    OrderCreationService,
)

from rest_framework.response import (
    Response,
)


# =========================================================
# PreInvoice Detail
# =========================================================


class PreInvoiceDetailAPIView(
    generics.RetrieveAPIView,
):

    permission_classes = [
        IsAuthenticated,
    ]

    serializer_class = PreInvoiceDetailSerializer

    lookup_field = "pk"

    def get_queryset(
        self,
    ):

        return (
            PreInvoice.objects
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

# =========================================================
# Convert PreInvoice
# =========================================================


class PreInvoiceConvertAPIView(
    generics.CreateAPIView,
):

    permission_classes = [
        IsAuthenticated,
    ]

    def create(
        self,
        request,
        *args,
        **kwargs,
    ):

        order = (
            OrderCreationService
            .create_order_from_pre_invoice(
                pre_invoice_id=kwargs[
                    "pk"
                ],
                user=request.user,
            )
        )

        response_serializer = (
            OrderDetailSerializer(
                order,
                context={
                    "request": request,
                },
            )
        )

        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED,
        )
