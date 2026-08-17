from django.contrib import (
    admin,
)

from discounts.models.personal import (
    PersonalDiscountCode,
)

# =========================================================
# Personal Discount Code Inline
# =========================================================


class PersonalDiscountCodeInline(
    admin.TabularInline,
):

    model = PersonalDiscountCode

    extra = 0

    fields = (
        "code",
        "discount_percent",
        "max_discount_amount",
        "start",
        "end",
        "is_used",
    )

    ordering = (
        "-start",
    )

    # =====================================================
    # Permissions
    # =====================================================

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

        return (
            request.user.is_superuser
            or (
                request.user.is_staff
                and request.user.has_perm(
                    "discounts.delete_personaldiscountcode",
                )
            )
        )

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
                    "discounts.view_personaldiscountcode",
                )
            )
        )
