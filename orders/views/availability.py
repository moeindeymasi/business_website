from rest_framework import (
    generics,
    status,
)

from rest_framework.permissions import (
    IsAuthenticated,
)

from rest_framework.response import (
    Response,
)

from ..models.availability import (
    AvailabilityRequest,
)

from common.mixins.responses import (
    BaseResponseMixin,
)

from ..serializers import (
    AvailabilityRequestCreateSerializer,
    AvailabilityRequestListSerializer,
    AvailabilityRequestCheckoutSerializer,
)

from ..services.availability_checkout import (
    AvailabilityRequestCheckoutService,
)

from .. import (
    custom_exceptions,
)


# =========================================================
# Availability Request Create
# =========================================================


class AvailabilityRequestCreateAPIView(
    generics.CreateAPIView,
):

    permission_classes = [
        IsAuthenticated,
    ]

    serializer_class = (
        AvailabilityRequestCreateSerializer
    )

    def perform_create(
        self,
        serializer,
    ):

        serializer.save(
            user=self.request.user,
        )


# =========================================================
# Availability Request List
# =========================================================


class AvailabilityRequestListAPIView(
    BaseResponseMixin,
    generics.ListAPIView,
):

    success_detail = (
        ".درخواست های موجودی با موفقیت دریافت شدند"
    )

    permission_classes = [
        IsAuthenticated,
    ]

    serializer_class = (
        AvailabilityRequestListSerializer
    )

    def get_queryset(
        self,
    ):

        return (
            AvailabilityRequest.objects
            .filter(
                user=self.request.user,
            )
            .select_related(
                "variant",
                "variant__product",
            )
            .order_by(
                "-created_date",
            )
        )


# =========================================================
# Availability Request Checkout
# =========================================================


class AvailabilityRequestCheckoutAPIView(
    generics.CreateAPIView,
):

    success_detail = (
        "پیش‌فاکتور با موفقیت ساخته شد."
    )

    permission_classes = [
        IsAuthenticated,
    ]

    serializer_class = (
        AvailabilityRequestCheckoutSerializer
    )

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

        availability_request = (
            AvailabilityRequest.objects
            .filter(
                pk=kwargs["pk"],
                user=request.user,
            )
            .select_related(
                "variant",
                "variant__product",
            )
            .first()
        )

        if not availability_request:

            raise (
                custom_exceptions
                .AvailabilityRequestNotFoundException()
            )

        result = (
            AvailabilityRequestCheckoutService
            .create_preinvoice(
                availability_request=(
                    availability_request
                ),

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
        # Confirmation Required
        # =================================================

        if result[
            "requires_confirmation"
        ]:

            shortages = []

            for shortage in (
                result["shortages"]
            ):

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
                        "موجودی کالای درخواست شده "
                        "کاهش یافته است. در صورت تایید، "
                        "تعداد موجود فعلی برای شما "
                        "در پیش‌فاکتور لحاظ خواهد شد."
                    ),

                    "shortages": shortages,
                },

                status=(
                    status.HTTP_200_OK
                ),
            )

        # =================================================
        # PreInvoice Created
        # =================================================

        preinvoice = (
            result["preinvoice"]
        )

        return Response(
            {
                "pre_invoice_id": (
                    preinvoice.id
                ),
            },

            status=(
                status.HTTP_201_CREATED
            ),
        )
