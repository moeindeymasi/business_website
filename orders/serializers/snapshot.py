from rest_framework import serializers

from ..models import (
    AddressSnapshot,
    CustomerSnapshot,
    ShippingMethodSnapshot,
    ProductSnapshot,
)

# =========================================================
# Snapshots
# =========================================================


class CustomerSnapshotSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomerSnapshot
        fields = (
            "id",
            "user",
            "full_name",
            "phone",
            "email",
        )
        read_only_fields = fields


class AddressSnapshotSerializer(serializers.ModelSerializer):
    class Meta:
        model = AddressSnapshot
        fields = (
            "id",
            "receiver_name",
            "phone",
            "province",
            "city",
            "address",
            "postal_code",
        )
        read_only_fields = fields


class ShippingMethodSnapshotSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShippingMethodSnapshot
        fields = (
            "id",
            "shipping_method",
            "title",
            "code",
        )
        read_only_fields = fields


class ProductSnapshotSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductSnapshot
        fields = (
            "id",
            "product_name",
            "variant_option_values",
            "variant_sku",
        )
        read_only_fields = fields
