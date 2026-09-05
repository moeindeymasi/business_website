from django.conf import (
    settings,
)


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


from rest_framework.views import (
    APIView,
)


from orders.models.order import (
    Order,
)

from common.mixins.responses import (
    BaseResponseMixin,
)

from .serializers import (
    CreatePaymentAttemptSerializer,
    PaymentAttemptSerializer,
    PaymentCallbackSerializer,
)


from .services.payment import (
    PaymentService,
)


from .services.payment_callback import (
    PaymentCallbackService,
)


# =========================================================
# Create Payment Attempt
# =========================================================


class PaymentAttemptCreateAPIView(
    BaseResponseMixin,
    generics.CreateAPIView,
):

    success_detail = (
        "تلاش پرداخت با موفقیت ساخته شد."
    )

    permission_classes = [
        IsAuthenticated,
    ]

    serializer_class = (
        CreatePaymentAttemptSerializer
    )

    def create(
        self,
        request,
        *args,
        **kwargs,
    ):

        # -------------------------------------------------
        # 1. Validate Request
        # -------------------------------------------------

        serializer = self.get_serializer(
            data=request.data,
        )

        serializer.is_valid(
            raise_exception=True,
        )

        # -------------------------------------------------
        # 2. Resolve Order
        # -------------------------------------------------

        order = (
            Order.objects
            .filter(
                pk=kwargs[
                    "order_id"
                ],
                user=request.user,
            )
            .first()
        )

        if not order:

            return Response(
                {
                    "detail": (
                        "سفارش پیدا نشد."
                    ),
                },
                status=(
                    status.HTTP_404_NOT_FOUND
                ),
            )

        # -------------------------------------------------
        # 3. Get Confirmation Data
        # -------------------------------------------------

        allow_partial = (
            serializer
            .validated_data
            .get(
                "allow_partial",
                False,
            )
        )

        confirm_changes = (
            serializer
            .validated_data
            .get(
                "confirm_changes",
                False,
            )
        )

        accepted_quantities = (
            serializer
            .validated_data
            .get(
                "accepted_quantities",
                {},
            )
        )

        # -------------------------------------------------
        # 4. Final Payment Validation
        # -------------------------------------------------

        result = (
            PaymentService
            .create_payment_attempt(
                order_id=order.id,
                allow_partial=(
                    allow_partial
                ),
                accepted_quantities=(
                    accepted_quantities
                ),
                confirm_changes=(
                    confirm_changes
                ),
            )
        )

        # -------------------------------------------------
        # 5. Confirmation Required
        # -------------------------------------------------

        if result.get(
            "requires_confirmation"
        ):

            return Response(
                {
                    "requires_confirmation": True,
                    "confirmation_type": (
                        result.get(
                            "confirmation_type"
                        )
                    ),
                    "message": (
                        result.get(
                            "message"
                        )
                    ),
                    "shortages": (
                        result.get(
                            "shortages",
                            [],
                        )
                    ),
                    "pricing": (
                        result.get(
                            "pricing",
                            {},
                        )
                    ),
                },
                status=(
                    status.HTTP_409_CONFLICT
                ),
            )

        # -------------------------------------------------
        # 6. Payment Attempt Created
        # -------------------------------------------------

        payment_attempt = (
            result[
                "payment_attempt"
            ]
        )

        response_serializer = (
            PaymentAttemptSerializer(
                payment_attempt,
            )
        )

        # -------------------------------------------------
        # 7. Response
        # -------------------------------------------------

        return Response(
            {
                "payment_attempt": (
                    response_serializer.data
                ),
                "pricing": (
                    result.get(
                        "pricing",
                        {},
                    )
                ),
            },
            status=(
                status.HTTP_201_CREATED
            ),
        )


# =========================================================
# Initiate Payment
# =========================================================


class PaymentAttemptInitiateAPIView(
    BaseResponseMixin,
    APIView,
):

    success_detail = (
        "تلاش پرداخت با موفقیت به درگاه پرداخت ارسال شد."
    )

    permission_classes = [
        IsAuthenticated,
    ]

    def post(
        self,
        request,
        attempt_id,
    ):

        # -------------------------------------------------
        # Initiate Payment
        # -------------------------------------------------

        result = (
            PaymentService
            .initiate_payment(
                payment_attempt_id=(
                    attempt_id
                ),
                user=request.user,
            )
        )

        # -------------------------------------------------
        # Response
        # -------------------------------------------------

        return Response(
            {
                "payment_attempt_id": (
                    result[
                        "payment_attempt"
                    ].id
                ),
                "payment_url": (
                    result[
                        "payment_url"
                    ]
                ),
            },
            status=status.HTTP_200_OK,
        )


# =========================================================
# Payment Callback
# =========================================================


class PaymentCallbackAPIView(
    BaseResponseMixin,
    APIView,
):

    success_detail = (
        "نتیجه پرداخت با موفقیت دریافت شد."
    )

    permission_classes = []

    authentication_classes = []

    def get(
        self,
        request,
        gateway_name,
        *args,
        **kwargs,
    ):

        # -------------------------------------------------
        # 1. Validate Callback Data
        # -------------------------------------------------

        serializer = (
            PaymentCallbackSerializer(
                data=request.query_params,
            )
        )

        serializer.is_valid(
            raise_exception=True,
        )

        # -------------------------------------------------
        # 2. Resolve Authority
        # -------------------------------------------------

        authority = (
            serializer
            .validated_data
            .get(
                "authority"
            )
        )

        status_param = (
            serializer
            .validated_data
            .get(
                "status"
            )
        )

        # -------------------------------------------------
        # 3. Handle Callback
        # -------------------------------------------------

        payment_attempt = (
            PaymentCallbackService
            .handle_callback(
                authority=authority,
                status_param=status_param,
                callback_data=dict(
                    request.query_params
                ),
                gateway_name=gateway_name,
            )
        )

        # -------------------------------------------------
        # 4. Response
        # -------------------------------------------------

        response_serializer = (
            PaymentAttemptSerializer(
                payment_attempt,
            )
        )

        return Response(
            response_serializer.data,
            status=status.HTTP_200_OK,
        )
