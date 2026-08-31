from rest_framework import (
    serializers,
)

# =====================================================
# Address
# =====================================================


class CheckoutAddressSerializer(
    serializers.Serializer,
):

    receiver_name = serializers.CharField(
        max_length=255,
    )

    province = serializers.CharField(
        max_length=100,
    )

    city = serializers.CharField(
        max_length=100,
    )

    address = serializers.CharField()

    postal_code = serializers.CharField(
        max_length=20,
    )

# =====================================================
# Checkout
# =====================================================


class CheckoutSerializer(
    serializers.Serializer,
):

    shipping_method_id = (
        serializers.IntegerField(
            min_value=1,
        )
    )

    address = CheckoutAddressSerializer(
        required=False,
    )

    discount_code = (
        serializers.CharField(
            required=False,
            allow_blank=True,
            allow_null=True,
            max_length=100,
        )
    )

    accepted = (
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
