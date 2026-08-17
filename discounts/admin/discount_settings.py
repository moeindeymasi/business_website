from django.contrib import (
    admin,
)

from common.admin.audit import (
    AuditAdmin,
)

from common.mixins.admin import (
    JalaliDateAdminMixin,
)

from common.utils.logger import (
    log_admin,
)

from discounts.models.discount_settings import (
    PurchaseAmountDiscountSettings,
)

from discounts.models import (
    ReferralDiscountSettings,
)


# =========================================================
# Purchase Amount Discount Settings
# =========================================================

@admin.register(
    PurchaseAmountDiscountSettings
)
class PurchaseAmountDiscountSettingsAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = (
        "PERSONAL_DISCOUNT_SETTINGS"
    )

    list_display = (
        "id",
        "title",
        "discount_percent_display",
        "max_discount_amount",
        "min_purchase_amount",
    )

    search_fields = (
        "title",
    )

    ordering = (
        "-created_date",
    )

    # =====================================================
    # Fields
    # =====================================================

    def get_fieldsets(
        self,
        request,
        obj=None,
    ):

        if obj:

            return (
                (
                    "اطلاعات",
                    {
                        "fields": (
                            "title",
                            "discount_percent",
                            "max_discount_amount",
                            "min_purchase_amount",
                            "validity_days",
                        ),
                    },
                ),
                (
                    "تاریخ ها",
                    {
                        "fields": (
                            "jalali_created_date",
                            "jalali_updated_date",
                        )
                    },
                ),
            )

        return (
            (
                "اطلاعات",
                {
                    "fields": (
                        "title",
                        "discount_percent",
                        "max_discount_amount",
                        "min_purchase_amount",
                        "validity_days",
                    ),
                },
            ),
        )

    # =====================================================
    # Discount Percent Display
    # =====================================================

    @admin.display(
        description="درصد تخفیف",
        ordering="discount_percent",
    )
    def discount_percent_display(
        self,
        obj,
    ):

        return (
            f"{obj.discount_percent}%"
        )

    # =====================================================
    # Permissions
    # =====================================================

    def has_add_permission(
        self,
        request,
    ):

        return (
            request.user.is_superuser
            or (
                request.user.is_staff
                and request.user.has_perm(
                    "discounts.add_purchaseamountdiscountsettings"
                )
            )
        )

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
                    "discounts.delete_purchaseamountdiscountsettings"
                )
            )
        )

    def has_change_permission(
        self,
        request,
        obj=None,
    ):

        return (
            request.user.is_superuser
            or (
                request.user.is_staff
                and request.user.has_perm(
                    "discounts.change_purchaseamountdiscountsettings"
                )
            )
        )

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
                    "discounts.view_purchaseamountdiscountsettings"
                )
            )
        )

    def has_module_permission(
        self,
        request,
    ):

        return (
            request.user.is_superuser
            or (
                request.user.is_staff
                and request.user.has_perm(
                    "discounts.view_purchaseamountdiscountsettings"
                )
            )
        )


# =========================================================
# Referral Discount Settings
# =========================================================

@admin.register(
    ReferralDiscountSettings
)
class ReferralDiscountSettingsAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = (
        "DISCOUNT_REFERRAL_SETTINGS"
    )

    list_display = (
        "id",
        "discount_percent_display",
        "max_discount_amount",
        "validity_days",
    )

    readonly_fields = (
        "jalali_created_date",
        "jalali_updated_date",
    )

    # =====================================================
    # Fields
    # =====================================================

    def get_fieldsets(
        self,
        request,
        obj=None,
    ):

        if obj:

            return (
                (
                    "اطلاعات",
                    {
                        "fields": (
                            "discount_percent",
                            "max_discount_amount",
                            "validity_days",
                        ),
                    },
                ),
                (
                    "تاریخ ها",
                    {
                        "fields": (
                            "jalali_created_date",
                            "jalali_updated_date",
                        )
                    },
                ),
            )

        return (
            (
                "اطلاعات",
                {
                    "fields": (
                        "discount_percent",
                        "max_discount_amount",
                        "validity_days",
                    ),
                },
            ),
        )

    # =====================================================
    # Discount Percent Display
    # =====================================================

    @admin.display(
        description="درصد تخفیف",
        ordering="discount_percent",
    )
    def discount_percent_display(
        self,
        obj,
    ):

        return (
            f"{obj.discount_percent}%"
        )

    # =====================================================
    # Permissions
    # =====================================================

    def has_add_permission(
        self,
        request,
    ):

        return (
            not ReferralDiscountSettings.objects.exists()
            and (
                request.user.is_superuser
                or (
                    request.user.is_staff
                    and request.user.has_perm(
                        "discounts.add_referraldiscountsettings"
                    )
                )
            )
        )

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
                    "discounts.delete_referraldiscountsettings"
                )
            )
        )

    def has_change_permission(
        self,
        request,
        obj=None,
    ):

        return (
            request.user.is_superuser
            or (
                request.user.is_staff
                and request.user.has_perm(
                    "discounts.change_referraldiscountsettings"
                )
            )
        )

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
                    "discounts.view_referraldiscountsettings"
                )
            )
        )

    def has_module_permission(
        self,
        request,
    ):

        return (
            request.user.is_superuser
            or (
                request.user.is_staff
                and request.user.has_perm(
                    "discounts.view_referraldiscountsettings"
                )
            )
        )
