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
    Cart,
)


from .inlines import (
    CartItemInline,
)


# =========================================================
# Cart Admin
# =========================================================


@admin.register(
    Cart
)
class CartAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "CART"

    list_display = (
        "id",
        "user",
        "items_count",
        "jalali_created_date",
        "jalali_updated_date",
    )

    search_fields = (
        "user__username",
        "user__email",
    )

    readonly_fields = (
        "user",
        "jalali_created_date",
        "jalali_updated_date",
        "items_count",
    )

    inlines = (
        CartItemInline,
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
                "اطلاعات سبد",
                {
                    "fields": (
                        "user",
                        "items_count",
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

    @admin.display(
        description="تعداد آیتم ها",
    )
    def items_count(
        self,
        obj,
    ):

        return obj.items.count()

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
                    "cart.view_cart"
                )
            )
        )

    def has_module_permission(
        self,
        request,
    ):

        return False
