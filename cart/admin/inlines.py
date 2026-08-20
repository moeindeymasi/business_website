from django.contrib import (
    admin,
)

from ..models import (
    CartItem,
)

from common.mixins.admin import (
    JalaliDateAdminMixin,
)

# =========================================================
# Cart Item Inline
# =========================================================


class CartItemInline(
    JalaliDateAdminMixin,
    admin.TabularInline,
):

    model = CartItem

    extra = 0

    fields = (
        "variant",
        "quantity",
        "final_price",
        "jalali_created_date",
    )

    readonly_fields = (
        "variant",
        "quantity",
        "final_price",
        "jalali_created_date",
    )

    def final_price(
        self,
        obj,
    ):

        return obj.variant.get_final_price()

    final_price.short_description = (
        "قیمت نهایی"
    )

    def has_add_permission(
        self,
        request,
        obj=None,
    ):

        return False

    def has_delete_permission(
        self,
        request,
        obj=None,
    ):

        return False

    def has_change_permission(
        self,
        request,
        obj=None,
    ):

        return False

    def has_view_permission(
        self,
        request,
        obj=None,
    ):

        return (
            request.user.is_superuser
            or (
                request.user.is_staff
                and request.user.has_perm(
                    "cart.view_cart",
                )
            )
        )
