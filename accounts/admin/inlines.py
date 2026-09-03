from django.contrib import (
    admin,
)

from discounts.models.personal import (
    PersonalDiscountCode,
)

from common.admin.forms import (
    ThousandsSeparatorNumberInputForm,
)

from common.utils.date import (
    to_jalali,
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
        "display_discount_percent",
        "display_max_discount_amount",
        "display_start",
        "display_end",
        "is_used",
    )

    readonly_fields = (
        "display_start",
        "display_end",
        "display_discount_percent",
        "display_max_discount_amount",
    )

    ordering = (
        "-start",
    )

    # =====================================================
    # Percent Display
    # =====================================================

    @admin.display(
        description="درصد تخفیف",
        ordering="discount_percent",
    )
    def display_discount_percent(
        self,
        obj,
    ):

        return (
            f"{obj.discount_percent}%"
        )

    # =====================================================
    # Price Display
    # =====================================================

    @admin.display(
        description="حداکثر مبلغ تخفیف (تومان)",
    )
    def display_max_discount_amount(
        self,
        obj,
    ):
        if obj.max_discount_amount is None:
            return "-"

        return f"{obj.max_discount_amount:,}"

    # =====================================================
    # Date Display
    # =====================================================

    @admin.display(
        description="تاریخ شروع",
    )
    def display_start(
        self,
        obj,
    ):

        if not obj or not obj.start:
            return "-"

        return to_jalali(
            obj.start,
            "%Y/%m/%d - %H:%M:%S",
        )

    @admin.display(
        description="تاریخ پایان",
    )
    def display_end(
        self,
        obj,
    ):

        if not obj or not obj.end:
            return "-"

        return to_jalali(
            obj.end,
            "%Y/%m/%d - %H:%M:%S",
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
                    "accounts.view_user",
                )
            )
        )
