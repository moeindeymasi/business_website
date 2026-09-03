from django.contrib import (
    admin,
)

from common.admin.audit import (
    AuditAdmin,
)

from common.mixins.admin import (
    JalaliDateAdminMixin,
)

from ..models import (
    ShippingMethod,
)

from django.utils.html import (
    format_html,
)


# =========================================================
# ShippingMethod Admin
# =========================================================

@admin.register(ShippingMethod)
class ShippingMethodAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "SHIPPING_METHOD"

    list_display = (
        "id",
        "title",
        "code",
        "display_is_active",
        "jalali_created_date",
    )

    list_filter = (
        "is_active",
    )

    search_fields = (
        "title",
    )

    ordering = (
        "-created_date",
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
                            "title",
                            "code",
                        )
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
                        "code",
                    )
                },
            ),
        )

    # =====================================================
    # Displays
    # =====================================================

    @admin.display(
        description="وضعیت",
    )
    def display_is_active(
        self,
        obj,
    ):

        if obj.is_active:

            return format_html(
                '<span style="color: green; font-weight: bold;">فعال</span>'
            )

        return format_html(
            '<span style="color: red; font-weight: bold;">غیر فعال</span>'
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
                    "orders.add_shippingmethod",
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
                    "orders.change_shippingmethod",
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
                    "orders.delete_shippingmethod",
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
                    "orders.view_shippingmethod",
                )
            )
        )
