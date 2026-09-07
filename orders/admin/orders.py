from django.contrib import (
    admin,
    messages,
)

from django.shortcuts import (
    redirect,
)

from django.urls import (
    path,
    reverse,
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

from common.utils.logger import (
    log_admin,
)

from ..enums import (
    OrderStatus,
)

from ..models import (
    Order,
)

from ..services.state_machines import (
    OrderStateMachine,
)

from discounts.services.checkout import (
    CheckoutDiscountService,
)

from .inlines import (
    OrderItemInline,
)


# =========================================================
# Order Admin
# =========================================================

@admin.register(Order)
class OrderAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "ORDER"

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

    inlines = (
        OrderItemInline,
    )

    readonly_fields = (
        "id",
        "user",
        "status_badge",
        "total",

        "order_actions",
        "payment_attempt_list_button",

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

    actions = (
        "action_process",
        "action_ready_to_ship",
        "action_ship",
        "action_deliver",
        "action_cancel",
    )

    # =====================================================
    # Fields
    # =====================================================

    def get_fieldsets(
        self,
        request,
        obj=None,
    ):

        links = ()

        if request.user.has_perm(
            "orders.change_order"
        ):
            links += (
                "order_actions",
            )

        fields = [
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
        ]

        if links:
            fields.append(
                (
                    "لینک ها",
                    {
                        "fields": links
                    },
                ),
            )

        return tuple(fields)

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

    # =========================================================
    # Other Displays
    # =========================================================

    @admin.display(
        description="وضعیت",
    )
    def status_badge(
        self,
        obj,
    ):

        color_map = {
            OrderStatus.PENDING: "orange",
            OrderStatus.CONFIRMED: "blue",
            OrderStatus.PROCESSING: "purple",
            OrderStatus.READY_TO_SHIP: "darkcyan",
            OrderStatus.SHIPPED: "teal",
            OrderStatus.DELIVERED: "green",
            OrderStatus.CANCELLED: "red",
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
    # Custom URLs
    # =====================================================

    def get_urls(
        self,
    ):

        urls = super().get_urls()

        custom_urls = [
            path(
                "<path:object_id>/transition/<str:target_status>/",
                self.admin_site.admin_view(
                    self.process_transition,
                ),
                name="orders-order-transition",
            ),
        ]

        return custom_urls + urls

    def process_transition(
        self,
        request,
        object_id,
        target_status,
    ):

        order = self.get_object(
            request,
            object_id,
        )

        if not order:

            self.message_user(
                request,
                "سفارش مورد نظر یافت نشد.",
                level=messages.ERROR,
            )

            return redirect(
                "admin:orders_order_changelist",
            )

        old_status = order.status

        try:

            OrderStateMachine.transition(
                order_id=order.id,
                target_status=target_status,
            )

            log_admin(
                event="ORDER_STATUS_CHANGED",
                request=request,
                user=request.user,
                object_id=order.pk,
                object_repr=str(order),
                changes={
                    "status": {
                        "old": old_status,
                        "new": target_status,
                    },
                },
            )

            self.message_user(
                request,
                f"وضعیت سفارش #{order.id} با موفقیت تغییر یافت.",
                level=messages.SUCCESS,
            )

        except Exception as e:

            log_admin(
                event="ORDER_STATUS_CHANGE_FAILED",
                request=request,
                user=request.user,
                object_id=order.pk,
                object_repr=str(order),
                changes={
                    "status": {
                        "old": old_status,
                        "target": target_status,
                    },
                    "error": str(e),
                },
            )

            self.message_user(
                request,
                f"خطا در تغییر وضعیت: {str(e)}",
                level=messages.ERROR,
            )

        return redirect(
            "admin:orders_order_change",
            object_id,
        )

    # =====================================================
    # Buttons
    # =====================================================

    @admin.display(
        description="تلاش های پرداخت سفارش",
    )
    def payment_attempt_list_button(
        self,
        obj,
    ):

        url = (
            reverse(
                "admin:payment_paymentattempt_changelist"
            )
            + f"?order__id={obj.pk}"
        )

        return format_html(
            '<a class="button" href="{}">'
            "مشاهده و مدیریت تلاش‌های پرداخت این سفارش"
            "</a>",
            url,
        )

    @admin.display(
        description="عملیات تغییر وضعیت",
    )
    def order_actions(
        self,
        obj,
    ):

        buttons = []

        possible_targets = OrderStateMachine.TRANSITIONS.get(
            obj.status,
            set(),
        )

        labels = {
            OrderStatus.PROCESSING: ("پردازش سفارش", "#17a2b8"),
            OrderStatus.READY_TO_SHIP: ("آماده ارسال", "#17a2b8"),
            OrderStatus.SHIPPED: ("ارسال سفارش", "#ffc107"),
            OrderStatus.DELIVERED: ("تحویل به مشتری", "#20c923"),
            OrderStatus.CANCELLED: ("لغو سفارش", "#dc3545"),
            OrderStatus.CONFIRMED: ("بازگشت به تایید شده", "#6c757d"),
        }

        current_status_bg_color = {
            OrderStatus.PENDING: "orange",
            OrderStatus.CONFIRMED: "blue",
            OrderStatus.PROCESSING: "purple",
            OrderStatus.READY_TO_SHIP: "darkcyan",
            OrderStatus.SHIPPED: "teal",
            OrderStatus.DELIVERED: "green",
            OrderStatus.CANCELLED: "red",
        }

        for target in possible_targets:

            if target in labels:

                label, bg_color = labels[target]

                url = f"{obj.id}/transition/{target}/"

                current_status_label = obj.get_status_display()

                buttons.append(
                    f'<span style="background-color:{current_status_bg_color};font-weight:bold;'
                    'color: white; padding : 3px; border-radius: 3px;">'
                    f'{current_status_label}'
                    '</span> | '
                    f'<a class="button" style="background-color: {bg_color}; '
                    f'color: white; margin-right: 3px;" href="{url}">{label}</a>'
                )

        return (
            format_html(
                "".join(buttons),
            )
            if buttons
            else "-"
        )

    # =====================================================
    # Actions
    # =====================================================

    def _execute_action(
        self,
        request,
        queryset,
        target_status,
        label,
    ):

        success_count = 0
        fail_count = 0

        for order in queryset:

            old_status = order.status

            try:

                OrderStateMachine.transition(
                    order_id=order.id,
                    target_status=target_status,
                )

                CheckoutDiscountService.free_discount_code(
                    code=order.discount_code
                )

                log_admin(
                    event="ORDER_STATUS_CHANGED",
                    request=request,
                    user=request.user,
                    object_id=order.pk,
                    object_repr=str(order),
                    changes={
                        "status": {
                            "old": old_status,
                            "new": target_status,
                        },
                    },
                )

                success_count += 1

            except Exception as e:

                log_admin(
                    event="ORDER_STATUS_CHANGE_FAILED",
                    request=request,
                    user=request.user,
                    object_id=order.pk,
                    object_repr=str(order),
                    changes={
                        "status": {
                            "old": old_status,
                            "target": target_status,
                        },
                        "error": str(e),
                    },
                )

                fail_count += 1

        if success_count > 0:

            self.message_user(
                request,
                f"وضعیت {success_count} سفارش به '{label}' تغییر کرد.",
                level=messages.SUCCESS,
            )

        if fail_count > 0:

            self.message_user(
                request,
                f"تغییر وضعیت برای {fail_count} سفارش مجاز نبود.",
                level=messages.WARNING,
            )

    @admin.action(
        description="پردازش سفارش‌های انتخاب‌شده",
    )
    def action_process(
        self,
        request,
        queryset,
    ):

        self._execute_action(
            request,
            queryset,
            OrderStatus.PROCESSING,
            "در حال آماده سازی",
        )

    @admin.action(
        description="آماده ارسال کردن سفارش‌های انتخاب‌شده",
    )
    def action_ready_to_ship(
        self,
        request,
        queryset,
    ):

        self._execute_action(
            request,
            queryset,
            OrderStatus.READY_TO_SHIP,
            "آماده ارسال",
        )

    @admin.action(
        description="ارسال سفارش‌های انتخاب‌شده",
    )
    def action_ship(
        self,
        request,
        queryset,
    ):

        self._execute_action(
            request,
            queryset,
            OrderStatus.SHIPPED,
            "ارسال شده",
        )

    @admin.action(
        description="تحویل سفارش‌های انتخاب‌شده",
    )
    def action_deliver(
        self,
        request,
        queryset,
    ):

        self._execute_action(
            request,
            queryset,
            OrderStatus.DELIVERED,
            "تحویل داده شده",
        )

    @admin.action(
        description="لغو سفارش‌های انتخاب‌شده",
    )
    def action_cancel(
        self,
        request,
        queryset,
    ):

        self._execute_action(
            request,
            queryset,
            OrderStatus.CANCELLED,
            "لغو شده",
        )

    # =====================================================
    # Permissions
    # =====================================================

    def has_add_permission(
        self,
        request,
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

        return (
            request.user.is_superuser
            or (
                request.user.is_staff
                and request.user.has_perm(
                    "orders.change_order",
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
                    "orders.view_order",
                )
            )
        )

    def has_module_permission(self, request):
        return (
            request.user.is_superuser
            or (
                request.user.is_staff
                and request.user.has_perm(
                    "orders.view_order",
                )
            )
        )
