from rest_framework import (
    serializers,
)


from cart.models.cart import (
    Cart,
)


from .cart_item import (
    CartItemSerializer,
)


# =========================================================
# Cart Serializer
# =========================================================


class CartRetrieveSerializer(
    serializers.ModelSerializer,
):

    items = CartItemSerializer(
        many=True,
        read_only=True,
    )

    total_price = serializers.SerializerMethodField()

    total_items = serializers.SerializerMethodField()

    class Meta:

        model = Cart

        fields = (
            "id",
            "items",
            "total_price",
            "total_items",
            "updated_date",
        )

    # =====================================================
    # Total Price
    # =====================================================

    def get_total_price(
        self,
        obj,
    ):

        total = 0

        for item in obj.items.select_related(
            "variant",
        ):

            total += (
                item.variant.final_price
                *
                item.quantity
            )

        return total

    # =====================================================
    # Total Items
    # =====================================================

    def get_total_items(
        self,
        obj,
    ):

        return sum(
            item.quantity
            for item in obj.items.all()
        )
