from django.contrib import (
    admin,
)

from django.http import (
    HttpResponseRedirect,
)

from django.urls import (
    reverse,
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

from discounts.models.personal import (
    PersonalDiscountCode,
)


# =========================================================
# Personal Discount Code
# =========================================================


@admin.register(
    PersonalDiscountCode
)
class PersonalDiscountCodeAdmin(
    AuditAdmin,
):

    object_name = (
        "PERSONAL_DISCOUNT_CODE"
    )

    list_display = (
        "id",
        "code",
        "user",
        "discount_percent_display",
        "max_discount_amount",
        "start",
        "end",
        "is_used",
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
                            "discount_percent",
                            "max_discount_amount",
                            "is_used",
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
                        "is_used",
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
                    "discount_percent",
                    "max_discount_amount",
                    "start",
                    "end",
                    "is_used",
                    "jalali_created_date",
                    "jalali_updated_date",
                )

            return (
                "user",
                "code",
                "is_used",
                "jalali_created_date",
                "jalali_updated_date",
            )

        return (
            "code",
            "is_used",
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
