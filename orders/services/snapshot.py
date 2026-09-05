from ..models import (
    AddressSnapshot,
    CustomerSnapshot,
    ShippingMethodSnapshot,
    ProductSnapshot,
)

from accounts.services.profile import (
    ProfileService,
)

from .. import (
    custom_exceptions,
)


class SnapshotService:

    # =====================================================
    # Customer Snapshot
    # =====================================================

    @staticmethod
    def create_customer_snapshot(
        user,
    ):

        full_name = user.profile.get_full_name()

        if not full_name:

            full_name = getattr(user, "username", "")

        return CustomerSnapshot.objects.create(
            user=user,
            full_name=full_name,
            phone=getattr(user, "phone", ""),
            email=getattr(user, "email", ""),
        )

    # =====================================================
    # Address Data
    # =====================================================

    @staticmethod
    def resolve_address_data(
        user,
        address_data,
    ):

        profile = user.profile

        # =====================================================
        # Case 1: Use Profile Address
        # =====================================================

        if not address_data:

            ProfileService.validate_address(
                profile,
            )

            return {
                "receiver_name": (
                    profile.get_full_name()
                    or ""
                ),

                "phone": (
                    getattr(user, "phone", "")
                ),

                "province": profile.province,

                "city": profile.city,

                "address": profile.address,

                "postal_code": profile.postal_code,
            }

        # =====================================================
        # Case 2: User Provided Address
        # =====================================================

        required_fields = (
            "province",
            "city",
            "address",
            "postal_code",
        )

        is_complete = all(
            address_data.get(field)
            for field in required_fields
        )

        if not is_complete:

            raise (
                custom_exceptions
                .IncompleteAddressException()
            )

        return {

            "receiver_name": (
                address_data.get(
                    "receiver_name"
                )
            ),

            "phone": (
                getattr(user, "phone", "")
            ),

            "province": (
                address_data["province"]
            ),

            "city": (
                address_data["city"]
            ),

            "address": (
                address_data["address"]
            ),

            "postal_code": (
                address_data["postal_code"]
            ),
        }

    # =====================================================
    # Address Snapshot
    # =====================================================

    @staticmethod
    def create_address_snapshot(
        user,
        address_data,
    ):

        resolved_address = (
            SnapshotService
            .resolve_address_data(
                user=user,
                address_data=address_data,
            )
        )

        return AddressSnapshot.objects.create(
            **resolved_address,
        )

    # =====================================================
    # Shipping Snapshot
    # =====================================================

    @staticmethod
    def create_shipping_snapshot(
        shipping_method,
    ):

        return ShippingMethodSnapshot.objects.create(
            shipping_method=shipping_method,
            title=shipping_method.title,
            code=getattr(shipping_method, "code", str(shipping_method.id)),
        )

    # =====================================================
    # Product Snapshot
    # =====================================================

    @staticmethod
    def create_product_snapshot(
        variant,
    ):
        option_values_snapshot = [
            {
                "option_id": value.option_id,
                "option": value.option.name,
                "value_id": value.id,
                "value": value.value,
            }
            for value in (
                variant.option_values
                .select_related("option")
                .all()
            )
        ]

        return ProductSnapshot.objects.create(
            product=variant.product,
            product_name=variant.product.title,
            variant_option_values=(
                option_values_snapshot
            ),
            variant_sku=variant.sku,
        )
