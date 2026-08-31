from rest_framework import (
    serializers,
)

from ..models import (
    PreInvoice,
    PreInvoiceItem,
)

from .snapshot import (
    AddressSnapshotSerializer,
    CustomerSnapshotSerializer,
    ShippingMethodSnapshotSerializer,
    ProductSnapshotSerializer,
)


# =========================================================
# PreInvoice Item Serializer
# =========================================================


class PreInvoiceItemSerializer(
    serializers.ModelSerializer,
):

    product_snapshot = (
        ProductSnapshotSerializer(
            read_only=True,
        )
    )

    class Meta:

        model = PreInvoiceItem

        fields = (
            "id",
            "variant",
            "product_snapshot",
            "quantity",
            "unit_price",
            "discount_amount",
            "total_price",
            "created_date",
            "updated_date",
        )

        read_only_fields = fields


# =========================================================
# PreInvoice Detail Serializer
# =========================================================


class PreInvoiceDetailSerializer(
    serializers.ModelSerializer,
):

    customer_snapshot = CustomerSnapshotSerializer(
        read_only=True,
    )

    address_snapshot = AddressSnapshotSerializer(
        read_only=True,
    )

    shipping_method_snapshot = (
        ShippingMethodSnapshotSerializer(
            read_only=True,
        )
    )

    items = PreInvoiceItemSerializer(
        many=True,
        read_only=True,
    )

    class Meta:

        model = PreInvoice

        fields = (
            "id",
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
