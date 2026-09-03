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
    PreInvoice,
)

from .inlines import (
    PreInvoiceItemInline,
)

from ..enums import (
    PreInvoiceStatus,
)


# =========================================================
# PreInvoice Admin
# =========================================================

@admin.register(PreInvoice)
class PreInvoiceAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "PREINVOICE"

    list_display = (
        "id",
        "user",
        "status_badge",
        "display_total",
        "jalali_created_date",
    )

    list_filter = (
        "status",
        "created_date",
    )

    search_fields = (
        "id",
        "user__username",
        "user__email",
    )

    ordering = (
        "-created_date",
    )

    readonly_fields = (
        "id",
        "user",
        "total",
        "status_badge",

        "display_original_total",
        "display_subtotal",
        "display_total",
        "display_items_discount_amount",
        "display_personal_discount_amount",
        "display_discount_amount",
        "display_discount_percent",

        "display_customer_full_name",
        "display_customer_phone",
        "display_customer_email",
        "display_address_receiver_name",
        "display_address_phone",
        "display_address_province",
        "display_address_city",
        "display_address_address",
        "display_address_postal_code",
        "display_shipping_method_title",
        "display_shipping_method_code",

        "jalali_created_date",
        "jalali_updated_date",
    )

    inlines = (
        PreInvoiceItemInline,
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
                        "user",
                        "status_badge",
                        "display_customer_full_name",
                        "display_customer_phone",
                        "display_customer_email",
                    )
                },
            ),
            (
                "آدرس",
                {
                    "fields": (
                        "display_address_receiver_name",
                        "display_address_phone",
                        "display_address_province",
                        "display_address_city",
                        "display_address_address",
                        "display_address_postal_code",
                    )
                },
            ),
            (
                "روش ارسال",
                {
                    "fields": (
                        "display_shipping_method_title",
                        "display_shipping_method_code",
                    )
                },
            ),
            (
                "قیمت و تخفیف",
                {
                    "fields": (
                        "display_original_total",
                        "display_subtotal",
                        "display_total",
                        "display_items_discount_amount",
                        "display_personal_discount_amount",
                        "display_discount_amount",
                        "display_discount_percent",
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

    # =====================================================
    # Display Price Fields
    # =====================================================

    @admin.display(
        description="قیمت اصلی کل (بدون تخفیف) (تومان)",
    )
    def display_original_total(
        self,
        obj,
    ):
        return f"{obj.original_total:,}"

    @admin.display(
        description="مبلغ آیتم‌ها (با تخفیف محصولات) (تومان)",
    )
    def display_subtotal(
        self,
        obj,
    ):
        return f"{obj.subtotal:,}"

    @admin.display(
        description="مبلغ نهایی قابل پرداخت (تومان)",
    )
    def display_total(
        self,
        obj,
    ):
        return f"{obj.total:,}"

    @admin.display(
        description="مبلغ تخفیف محصولات (تومان)",
    )
    def display_items_discount_amount(
        self,
        obj,
    ):
        return f"{obj.items_discount_amount:,}"

    @admin.display(
        description="مبلغ تخفیف شخصی (تومان)",
    )
    def display_personal_discount_amount(
        self,
        obj,
    ):
        return f"{obj.personal_discount_amount:,}"

    @admin.display(
        description="مبلغ کل تخفیف (تومان)",
    )
    def display_discount_amount(
        self,
        obj,
    ):
        return f"{obj.discount_amount:,}"

    @admin.display(
        description="درصد کل تخفیف",
    )
    def display_discount_percent(
        self,
        obj,
    ):
        return f"{obj.discount_percent}%"

    # =========================================================
    # Display Snapshot Fields
    # =========================================================

    @admin.display(
        description="نام خریدار",
    )
    def display_customer_full_name(
        self,
        obj,
    ):
        return obj.customer_snapshot.full_name

    @admin.display(
        description="شماره",
    )
    def display_customer_phone(
        self,
        obj,
    ):
        return obj.customer_snapshot.phone

    @admin.display(
        description="ایمیل",
    )
    def display_customer_email(
        self,
        obj,
    ):
        return obj.customer_snapshot.email

    @admin.display(
        description="نام گیرنده",
    )
    def display_address_receiver_name(
        self,
        obj,
    ):
        return obj.address_snapshot.receiver_name

    @admin.display(
        description="شماره تماس",
    )
    def display_address_phone(
        self,
        obj,
    ):
        return obj.address_snapshot.phone

    @admin.display(
        description="استان",
    )
    def display_address_province(
        self,
        obj,
    ):
        return obj.address_snapshot.province

    @admin.display(
        description="شهر",
    )
    def display_address_city(
        self,
        obj,
    ):
        return obj.address_snapshot.city

    @admin.display(
        description="آدرس",
    )
    def display_address_address(
        self,
        obj,
    ):
        return obj.address_snapshot.address

    @admin.display(
        description="کد پستی",
    )
    def display_address_postal_code(
        self,
        obj,
    ):
        return obj.address_snapshot.postal_code

    @admin.display(
        description="عنوان",
    )
    def display_shipping_method_title(
        self,
        obj,
    ):
        return obj.shipping_method_snapshot.title

    @admin.display(
        description="کد",
    )
    def display_shipping_method_code(
        self,
        obj,
    ):
        return obj.shipping_method_snapshot.code

    @admin.display(
        description="وضعیت",
    )
    def status_badge(
        self,
        obj,
    ):

        color_map = {
            PreInvoiceStatus.PENDING: "orange",
            PreInvoiceStatus.CONFIRMED: "blue",
            PreInvoiceStatus.STOCK_REQUEST_PENDING: "darkcyan",
            PreInvoiceStatus.CONVERTED: "green",
            PreInvoiceStatus.CANCELLED: "red",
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
                    "orders.view_preinvoice",
                )
            )
        )

    def has_module_permission(self, request):
        return (
            request.user.is_superuser
            or (
                request.user.is_staff
                and request.user.has_perm(
                    "orders.view_preinvoice",
                )
            )
        )
