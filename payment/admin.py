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

from .models import (
    PaymentAttempt,
)

from .enums import (
    PaymentAttemptStatus,
)

from common.utils.date import (
    to_jalali,
)

# =========================================================
# PaymentAttempt Admin
# =========================================================


@admin.register(PaymentAttempt)
class PaymentAttemptAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "PAYMENT_ATTEMPT"

    list_display = (
        "id",
        "order",
        "display_amount",
        "status_badge",
        "gateway",
        "tracking_code",
        "display_callback_status",
        "jalali_created_date",
        "display_expires_date",
    )

    list_filter = (
        "status",
        "gateway",
        "callback_received",
        "created_date",
    )

    search_fields = (
        "id",
        "order__id",
        "order__user__email",
        "tracking_code",
        "authority",
    )

    ordering = (
        "-created_date",
    )

    readonly_fields = (
        "id",
        "order",

        "display_amount",
        "status_badge",
        "gateway",

        "authority",
        "tracking_code",

        "display_expires_date",
        "display_callback_status",
        "display_callback_data",

        "ip_address",
        "user_agent",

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
                "اطلاعات پرداخت",
                {
                    "fields": (
                        "order",
                        "display_amount",
                        "status_badge",
                        "gateway",
                    )
                },
            ),
            (
                "اطلاعات درگاه",
                {
                    "fields": (
                        "authority",
                        "tracking_code",
                    )
                },
            ),
            (
                "Callback",
                {
                    "fields": (
                        "display_callback_status",
                        "display_callback_data",
                    )
                },
            ),
            (
                "اطلاعات امنیتی",
                {
                    "fields": (
                        "ip_address",
                        "user_agent",
                    )
                },
            ),
            (
                "تاریخ ها",
                {
                    "fields": (
                        "display_expires_date",
                        "jalali_created_date",
                        "jalali_updated_date",
                    )
                },
            ),
        )

    # =====================================================
    # Display Payment Fields
    # =====================================================

    @admin.display(
        description="مبلغ پرداخت",
    )
    def display_amount(
        self,
        obj,
    ):

        return f"{obj.amount:,}"

    # =====================================================
    # Display Status
    # =====================================================

    @admin.display(
        description="وضعیت",
    )
    def status_badge(
        self,
        obj,
    ):

        color_map = {
            PaymentAttemptStatus.PENDING: "orange",
            PaymentAttemptStatus.PAID: "green",
            PaymentAttemptStatus.FAILED: "red",
            PaymentAttemptStatus.EXPIRED: "red",
            PaymentAttemptStatus.CANCELLED: "darkcyan",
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

    # =====================================================
    # Display Expiration
    # =====================================================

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

    # =====================================================
    # Display Callback Status
    # =====================================================

    @admin.display(
        description="وضعیت Callback",
    )
    def display_callback_status(
        self,
        obj,
    ):

        if obj.callback_received:

            return format_html(
                '<span style="color: green; font-weight: bold;">دریافت شده</span>'
            )

        return format_html(
            '<span style="color: orange; font-weight: bold;">دریافت نشده</span>'
        )

    # =====================================================
    # Display Callback Data
    # =====================================================

    @admin.display(
        description="اطلاعات Callback",
    )
    def display_callback_data(
        self,
        obj,
    ):

        if not obj.callback_data:

            return "-"

        return format_html(
            "<pre style='white-space: pre-wrap; "
            "word-break: break-word; "
            "direction: ltr; "
            "text-align: left;'>{}</pre>",
            obj.callback_data,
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
                    "payment.view_paymentattempt",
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
                    "payment.view_paymentattempt",
                )
            )
        )
