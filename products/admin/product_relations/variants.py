from django.contrib import (
    admin,
)

from common.admin.audit import (
    AuditAdmin,
)

from common.mixins.admin import (
    JalaliDateAdminMixin,
)

from ...models.product_relations import (
    ProductVariant,
)

# =========================================================
# Product Variant Admin
# =========================================================


@admin.register(ProductVariant)
class ProductVariantAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "PRODUCT_VARIANT"

    list_display = (
        "id",
        "product",
        "variant_values_display",
        "sku",
        "price",
        "stock",
        "is_active",
        "jalali_created_date",
    )

    search_fields = (
        "product__title",
        "sku",
        "option_values__value",
    )

    list_filter = (
        "is_active",
        "product",
    )

    filter_horizontal = (
        "option_values",
    )

    ordering = (
        "product__title",
        "id",
    )

    readonly_fields = (
        "jalali_created_date",
        "jalali_updated_date",
    )

    fieldsets = (
        (
            "محصول",
            {
                "fields": (
                    "product",
                    "option_values",
                )
            },
        ),
        (
            "اطلاعات فروش",
            {
                "fields": (
                    "sku",
                    "price",
                    "stock",
                    "is_active",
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
    # Variant Values
    # =====================================================

    @admin.display(
        description="ترکیب",
    )
    def variant_values_display(
        self,
        obj,
    ):

        values = (
            obj.option_values
            .select_related(
                "option",
            )
            .all()
        )

        if not values:

            return "بدون گزینه"

        return " / ".join(
            f"{value.option.name}: "
            f"{value.value}"
            for value in values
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
                    "products.add_productvariant",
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
                    "products.delete_productvariant",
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
                    "products.change_productvariant",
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
                    "products.view_productvariant",
                )
            )
        )

    def has_module_permission(
        self,
        request,
    ):

        return False
