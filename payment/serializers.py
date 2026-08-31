from rest_framework import (
    serializers,
)

from .models import (
    PaymentAttempt,
)


# =========================================================
# Create Payment Attempt
# =========================================================


class CreatePaymentAttemptSerializer(
    serializers.Serializer,
):

    allow_partial = (
        serializers.BooleanField(
            required=False,
            default=False,
        )
    )

    confirm_changes = (
        serializers.BooleanField(
            required=False,
            default=False,
        )
    )

    accepted_quantities = (
        serializers.DictField(
            child=(
                serializers.IntegerField(
                    min_value=0,
                )
            ),
            required=False,
            allow_empty=True,
        )
    )


# =========================================================
# Payment Attempt Output
# =========================================================


class PaymentAttemptSerializer(
    serializers.ModelSerializer,
):

    class Meta:

        model = PaymentAttempt

        fields = (
            "id",
            "order",
            "gateway",
            "amount",
            "status",
            "authority",
            "tracking_code",
            "expires_date",
            "callback_received",
            "callback_data",
            "created_date",
            "updated_date",
        )

        read_only_fields = fields


# =========================================================
# Payment Callback Input
# =========================================================


class PaymentCallbackSerializer(
    serializers.Serializer,
):

    Authority = (
        serializers.CharField(
            required=False,
            allow_blank=True,
        )
    )

    Status = (
        serializers.CharField(
            required=False,
            allow_blank=True,
        )
    )

    authority = (
        serializers.CharField(
            required=False,
            allow_blank=True,
        )
    )

    status = (
        serializers.CharField(
            required=False,
            allow_blank=True,
        )
    )

    def validate(
        self,
        attrs,
    ):

        if (
            "Authority" in attrs
            and "authority" not in attrs
        ):

            attrs["authority"] = (
                attrs["Authority"]
            )

        if (
            "Status" in attrs
            and "status" not in attrs
        ):

            attrs["status"] = (
                attrs["Status"]
            )

        return attrs
