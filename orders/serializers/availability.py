from rest_framework import (
    serializers,
)

from ..models import (
    AvailabilityRequest,
)

from ..enums import (
    AvailabilityRequestStatus,
)

from .checkout import (
    CheckoutAddressSerializer,
)

# =========================================================
# Availability Request Create
# =========================================================


class AvailabilityRequestCreateSerializer(
    serializers.ModelSerializer,
):

    class Meta:

        model = AvailabilityRequest

        fields = (
            "variant",
            "quantity",
        )

    # =====================================================
    # Quantity Validation
    # =====================================================

    def validate_quantity(
        self,
        value,
    ):

        if value <= 0:

            raise serializers.ValidationError(
                "تعداد باید بیشتر از صفر باشد."
            )

        return value

    # =====================================================
    # Object Level Validation
    # =====================================================

    def validate(
        self,
        attrs,
    ):

        variant = attrs.get("variant")
        quantity = attrs.get("quantity")
        user = self.context["request"].user

        # ۱. اگر محصول همین حالا موجودی کافی دارد
        if variant and hasattr(variant, "stock") and variant.stock >= quantity:

            raise serializers.ValidationError(
                "این محصول در حال حاضر موجود است و نیازی به ثبت درخواست نیست."
            )

        # ۲. بررسی درخواست فعال تکراری برای همین واریانت
        existing_request = AvailabilityRequest.objects.filter(
            user=user,
            variant=variant,
            status=AvailabilityRequestStatus.PENDING,
        ).exists()

        if existing_request:

            raise serializers.ValidationError(
                "شما قبلاً یک درخواست در حال بررسی برای این محصول ثبت کرده‌اید."
            )

        return attrs


# =========================================================
# Availability Request List
# =========================================================


class AvailabilityRequestListSerializer(
    serializers.ModelSerializer,
):

    url = serializers.SerializerMethodField()

    variant_title = serializers.CharField(
        source="variant.product.title",
        read_only=True,
    )

    class Meta:

        model = AvailabilityRequest

        fields = (
            "id",
            "variant",
            "variant_title",
            "quantity",
            "status",
            "admin_note",
            "created_date",
            "updated_date",
            "url",
        )

        read_only_fields = fields

    # =====================================================
    # URL
    # =====================================================

    def get_url(
        self,
        obj,
    ):

        request = self.context.get(
            "request"
        )

        if not request:

            return obj.get_absolute_url()

        return request.build_absolute_uri(
            obj.get_absolute_url()
        )

# =========================================================
# Availability Request Detail
# =========================================================


class AvailabilityRequestDetailSerializer(
    serializers.ModelSerializer,
):

    class Meta:

        model = AvailabilityRequest

        fields = (
            "id",
            "user",
            "variant",
            "quantity",
            "status",
            "admin_note",
            "created_date",
            "updated_date",
        )

        read_only_fields = fields

# =========================================================
# Availability Request Checkout
# =========================================================


class AvailabilityRequestCheckoutSerializer(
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
