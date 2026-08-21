from rest_framework import (
    serializers,
)


from cart.models.cart_item import (
    CartItem,
)

from products.models import (
    ProductVariant,
)

# =========================================================
# Cart Item Variant
# =========================================================


class CartItemVariantSerializer(
    serializers.Serializer,
):

    id = serializers.IntegerField()

    title = serializers.CharField(
        source="product.title",
    )

    sku = serializers.CharField()


# =========================================================
# Cart Item
# =========================================================


class CartItemSerializer(
    serializers.ModelSerializer,
):

    variant = CartItemVariantSerializer(
        read_only=True,
    )

    unit_price = serializers.SerializerMethodField()

    total_price = serializers.SerializerMethodField()

    class Meta:

        model = CartItem

        fields = (
            "id",
            "variant",
            "quantity",
            "unit_price",
            "total_price",
        )

    # =====================================================
    # Unit Price
    # =====================================================

    def get_unit_price(
        self,
        obj,
    ):

        return (
            obj.variant.final_price
        )

    # =====================================================
    # Total Price
    # =====================================================

    def get_total_price(
        self,
        obj,
    ):

        return (
            obj.variant.final_price
            *
            obj.quantity
        )

# =========================================================
# Cart Item Create
# =========================================================


class CartItemCreateSerializer(
    serializers.Serializer,
):

    variant = serializers.PrimaryKeyRelatedField(
        queryset=ProductVariant.objects.all(),
    )

    quantity = serializers.IntegerField(
        min_value=1,
        default=1,
    )

    # =====================================================
    # Validate Variant
    # =====================================================

    def validate_variant(
        self,
        variant,
    ):

        if not variant.is_active:

            raise serializers.ValidationError(
                "این تنوع محصول قابل خرید نیست."
            )

        if not variant.product.is_active:

            raise serializers.ValidationError(
                "این محصول قابل خرید نیست."
            )

        return variant

# =========================================================
# Cart Item Update
# =========================================================


class CartItemUpdateSerializer(
    serializers.Serializer,
):

    quantity = serializers.IntegerField(
        min_value=1,
    )
