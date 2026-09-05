from rest_framework import (
    generics,
    status,
)

from rest_framework.permissions import (
    IsAuthenticated,
)

from common.mixins.responses import (
    BaseResponseMixin,
)

from rest_framework.response import (
    Response,
)

from orders.serializers.checkout import (
    CheckoutSerializer,
)

from orders.serializers.preinvoice import (
    PreInvoiceDetailSerializer,
)

from orders.services.checkout import (
    CheckoutService,
)


# =========================================================
# Checkout
# =========================================================


class CheckoutAPIView(
    BaseResponseMixin,
    generics.CreateAPIView,
):

    success_detail = (
        "پیش‌فاکتور با موفقیت ساخته شد."
    )

    permission_classes = [
        IsAuthenticated,
    ]

    serializer_class = CheckoutSerializer

    def create(
        self,
        request,
        *args,
        **kwargs,
    ):

        serializer = self.get_serializer(
            data=request.data,
        )

        serializer.is_valid(
            raise_exception=True,
        )

        result = (
            CheckoutService
            .create_preinvoice(
                user=request.user,
                shipping_method_id=(
                    serializer
                    .validated_data
                    .get(
                        "shipping_method_id"
                    )
                ),
                address_data=(
                    serializer
                    .validated_data
                    .get(
                        "address"
                    )
                ),
                discount_code=(
                    serializer
                    .validated_data
                    .get(
                        "discount_code"
                    )
                ),
                accepted=(
                    serializer
                    .validated_data
                    .get(
                        "accepted",
                        False,
                    )
                ),
                accepted_quantities=(
                    serializer
                    .validated_data
                    .get(
                        "accepted_quantities"
                    )
                ),
            )
        )

        # =================================================
        # Confirmation Required (Shortages)
        # =================================================

        if result[
            "requires_confirmation"
        ]:

            shortages = []

            for shortage in result["shortages"]:

                shortages.append(
                    {
                        "variant_id": (
                            shortage[
                                "variant_id"
                            ]
                        ),
                        "requested_quantity": (
                            shortage[
                                "requested_quantity"
                            ]
                        ),
                        "available_quantity": (
                            shortage[
                                "available_quantity"
                            ]
                        ),
                    }
                )

            return Response(
                {
                    "requires_confirmation": True,
                    "message": (
                        "برخی از کالاهای سبد موجودی کافی ندارند. "
                        "در صورت تایید، تعداد موجود فعلی برای شما در پیش‌فاکتور لحاظ خواهد شد."
                    ),
                    "shortages": shortages,
                },
                status=status.HTTP_200_OK,
            )

        # =================================================
        # PreInvoice Created
        # =================================================

        preinvoice = result["preinvoice"]

        response_serializer = (
            PreInvoiceDetailSerializer(
                preinvoice,
                context={
                    "request": request,
                },
            )
        )

        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED,
        )
