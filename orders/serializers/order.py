from rest_framework import (
    serializers,
)

from ..models import (
    Order,
    OrderItem,
)

from .snapshot import (
    AddressSnapshotSerializer,
    CustomerSnapshotSerializer,
    ShippingMethodSnapshotSerializer,
    ProductSnapshotSerializer,
)

# =========================================================
# Order Item
# =========================================================


class OrderItemSerializer(
    serializers.ModelSerializer,
):

    product_snapshot = (
        ProductSnapshotSerializer(
            read_only=True,
        )
    )

    class Meta:

        model = OrderItem

        fields = (
            "id",
            "product_snapshot",
            "quantity",
            "unit_price",
            "discount_amount",
            "total_price",
        )

        read_only_fields = fields


# =========================================================
# Order Detail
# =========================================================


class OrderDetailSerializer(
    serializers.ModelSerializer,
):

    customer_snapshot = CustomerSnapshotSerializer(
        read_only=True,
    )

    address_snapshot = AddressSnapshotSerializer(
        read_only=True,
    )

    shipping_method_snapshot = ShippingMethodSnapshotSerializer(
        read_only=True,
    )

    items = OrderItemSerializer(
        many=True,
        read_only=True,
    )

    class Meta:

        model = Order

        fields = (
            "id",
            "order_number",
            "user",
            "customer_snapshot",
            "address_snapshot",
            "shipping_method_snapshot",
            "subtotal",
            "original_total",
            "items_discount_amount",
            "personal_discount_amount",
            "discount_amount",
            "discount_percent",
            "discount_code",
            "total",
            "status",
            "items",
            "created_date",
            "updated_date",
        )

        read_only_fields = fields


# =========================================================
# Order List
# =========================================================


class OrderListSerializer(
    serializers.ModelSerializer,
):
    url = serializers.SerializerMethodField()

    class Meta:

        model = Order

        fields = (
            "id",
            "order_number",
            "subtotal",
            "discount_amount",
            "total",
            "status",
            "created_date",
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
