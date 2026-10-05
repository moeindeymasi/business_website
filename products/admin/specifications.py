from django.contrib import (
    admin,
)

from common.admin.audit import (
    AuditAdmin,
)

from common.mixins.admin import (
    JalaliDateAdminMixin,
)

from ..models.specifications import (
    ProductSpecification,
    ProductSpecificationValue,
)

from .inlines import (
    ProductSpecificationValueInline,
)


# =========================================================
# Product Specification Admin
# =========================================================


@admin.register(ProductSpecification)
class ProductSpecificationAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "PRODUCT_SPECIFICATION"

    list_display = (
        "id",
        "name",
        "values_count",
        "products_count",
        "jalali_created_date",
    )

    search_fields = (
        "name",
    )

    ordering = (
        "name",
    )

    readonly_fields = (
        "values_count",
        "products_count",
        "jalali_created_date",
        "jalali_updated_date",
    )

    inlines = (
        ProductSpecificationValueInline,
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
                            "name",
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
                        "name",
                    )
                },
            ),
        )

    # =====================================================
    # Values Count
    # =====================================================

    @admin.display(
        description="تعداد مقادیر",
    )
    def values_count(
        self,
        obj,
    ):

        return obj.values.count()

    # =====================================================
    # Products Count
    # =====================================================

    @admin.display(
        description="تعداد محصولات",
    )
    def products_count(
        self,
        obj,
    ):

        return obj.products.count()

    # =====================================================
    # Delete Dependencies
    # =====================================================

    def get_deleted_objects(
        self,
        objs,
        request,
    ):

        (
            deleted_objects,
            model_count,
            perms_needed,
            protected,
        ) = super().get_deleted_objects(
            objs,
            request,
        )

        perms_needed.discard(
            ProductSpecificationValue
            ._meta
            .verbose_name
        )

        return (
            deleted_objects,
            model_count,
            perms_needed,
            protected,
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
                    "products.add_productspecification",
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
                    "products.delete_productspecification",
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
                    "products.change_productspecification",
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
                    "products.view_productspecification",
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
                    "products.view_productspecification",
                )
            )
        )
