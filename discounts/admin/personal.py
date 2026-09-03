from django.contrib import (
    admin,
)

from django.http import (
    HttpResponseRedirect,
)

from django.urls import (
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

from discounts.models.personal import (
    PersonalDiscountCode,
)

from ..forms import (
    PersonalDiscountForm,
)

from common.utils.date import (
    to_jalali,
)

# =========================================================
# Personal Discount Code
# =========================================================


@admin.register(
    PersonalDiscountCode
)
class PersonalDiscountCodeAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = (
        "PERSONAL_DISCOUNT_CODE"
    )

    list_display = (
        "id",
        "code",
        "user",
        "display_discount_percent",
        "max_discount_amount",
        "display_start",
        "display_end",
        "display_is_used",
    )

    list_filter = (
        "is_used",
        "start",
        "end",
    )

    search_fields = (
        "code",
        "user__username",
        "user__email",
        "user__phonenumber",
    )

    ordering = (
        "-start",
    )

    form = PersonalDiscountForm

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
                            "user",
                            "code",
                            "display_discount_percent",
                            "max_discount_amount",
                            "display_is_used",
                        ),
                    },
                ),
                (
                    "زمان‌بندی",
                    {
                        "fields": (
                            "display_start",
                            "display_end",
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
                        "user",
                        "discount_percent",
                        "max_discount_amount",
                        "display_is_used",
                    ),
                },
            ),
            (
                "زمان‌بندی",
                {
                    "fields": (
                        "start",
                        "end",
                    ),
                },
            ),
        )

    def get_readonly_fields(
        self,
        request,
        obj=None,
    ):

        if obj:

            if obj.is_used:
                return (
                    "user",
                    "code",
                    "display_discount_percent",
                    "max_discount_amount",
                    "display_start",
                    "display_end",
                    "display_is_used",
                    "jalali_created_date",
                    "jalali_updated_date",
                )

            return (
                "user",
                "code",
                "display_is_used",
                "jalali_created_date",
                "jalali_updated_date",
            )

        return (
            "code",
            "display_is_used",
            "jalali_created_date",
            "jalali_updated_date",
        )

    # =====================================================
    # Initial Data
    # =====================================================

    def get_changeform_initial_data(
        self,
        request,
    ):

        initial = (
            super()
            .get_changeform_initial_data(
                request,
            )
        )

        user = request.GET.get(
            "user"
        )

        if user:
            initial["user"] = user

        return initial

    # =====================================================
    # Displays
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

    @admin.display(
        description="وضعیت مصرف",
    )
    def display_is_used(
        self,
        obj,
    ):

        if obj.is_used:

            return format_html(
                '<span style="color: green; font-weight: bold;">استفاده شده</span>'
            )

        return format_html(
            '<span style="color: red; font-weight: bold;">استفاده نشده</span>'
        )

    # =====================================================
    # Redirect
    # =====================================================

    def response_add(
        self,
        request,
        obj,
        post_url_continue=None,
    ):

        return HttpResponseRedirect(
            reverse(
                "admin:accounts_user_change",
                args=[
                    obj.user.pk,
                ],
            )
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
                    "discounts.add_personaldiscountcode"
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
                    "discounts.delete_personaldiscountcode"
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
                    "discounts.change_personaldiscountcode"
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
                    "discounts.view_personaldiscountcode"
                )
            )
        )

    def has_module_permission(
        self,
        request,
    ):

        return False
