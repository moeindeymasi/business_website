from django.contrib import (
    admin,
)

from django.utils.html import (
    format_html,
)

from common.admin.audit import (
    AuditAdmin,
)

from common.mixins.admin import (
    JalaliDateAdminMixin,
)

from ..models import (
    Reservation,
)

from ..enums import (
    ReservationStatus,
)

from common.utils.date import (
    to_jalali,
)

# =========================================================
# Reservation Admin
# =========================================================


@admin.register(Reservation)
class ReservationAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "RESERVATION"

    list_display = (
        "id",
        "order",
        "variant",
        "quantity",
        "status_badge",
        "jalali_created_date",
        "display_expires_date",
        "display_finalized_date",
    )

    list_filter = (
        "status",
        "created_date",
    )

    search_fields = (
        "id",
        "order__user__username",
        "variant__name",
    )

    ordering = (
        "-created_date",
    )

    readonly_fields = (
        "id",
        "availability_request",
        "order",
        "payment_attempt",
        "variant",
        "quantity",
        "status_badge",
        "display_expires_date",
        "display_finalized_date",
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

        return (
            (
                "اطلاعات",
                {
                    "fields": (
                        "status_badge",
                        "availability_request",
                        "order",
                        "payment_attempt",
                        "variant",
                        "quantity",
                    )
                },
            ),
            (
                "تاریخ ها",
                {
                    "fields": (
                        "display_expires_date",
                        "display_finalized_date",
                        "jalali_created_date",
                        "jalali_updated_date",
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
    def status_badge(
        self,
        obj,
    ):

        color_map = {
            ReservationStatus.ACTIVE: "orange",
            ReservationStatus.RELEASED: "darkcyan",
            ReservationStatus.EXPIRED: "red",
            ReservationStatus.FINALIZED: "green",
        }

        color = color_map.get(
            obj.status,
            "black",
        )

        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display(),
        )

    @admin.display(
        description="زمان انقضا",
    )
    def display_expires_date(
        self,
        obj,
    ):

        if not obj or not obj.expires_date:
            return "-"

        return to_jalali(
            obj.expires_date,
            "%Y/%m/%d - %H:%M:%S",
        )

    @admin.display(
        description="زمان نهایی شدن",
    )
    def display_finalized_date(
        self,
        obj,
    ):

        if not obj or not obj.finalized_date:
            return "-"

        return to_jalali(
            obj.finalized_date,
            "%Y/%m/%d - %H:%M:%S",
        )

    # =====================================================
    # Permissions
    # =====================================================

    def has_add_permission(
        self,
        request,
    ):

        return False

    def has_change_permission(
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
                    "orders.view_reservation",
                )
            )
        )

    def has_module_permission(
            self,
            request
    ):
        return (
            request.user.is_superuser
            or (
                request.user.is_staff
                and request.user.has_perm(
                    "orders.view_reservation",
                )
            )
        )
