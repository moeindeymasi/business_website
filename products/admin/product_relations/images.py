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

from ...models.product_relations import (
    ProductImage,
)


# =========================================================
# Product Image Admin
# =========================================================

@admin.register(ProductImage)
class ProductImageAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "PRODUCT_IMAGE"

    list_display = (
        "id",
        "product",
        "alt",
        "is_primary",
        "jalali_created_date",
    )

    search_fields = (
        "alt",
        "product__title",
    )

    ordering = (
        "product__title",
        "-created_date",
    )

    list_filter = (
        "is_primary",
        "product",
    )

    readonly_fields = (
        "jalali_created_date",
        "jalali_updated_date",
        "back_to_product_button",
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
                            "product",
                            "image",
                            "alt",
                            "is_primary",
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
                (
                    "لینک ها",
                    {
                        "fields": (
                            "back_to_product_button",
                        )
                    },
                ),
            )

        return (
            (
                "اطلاعات",
                {
                    "fields": (
                        "product",
                        "image",
                        "alt",
                    )
                },
            ),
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

        product = request.GET.get(
            "product"
        )

        if product:

            initial["product"] = product

        return initial

    # =====================================================
    # Buttons
    # =====================================================

    @admin.display(
        description="لینک محصول",
    )
    def back_to_product_button(
        self,
        obj,
    ):

        if obj is None:

            return "-"

        url = reverse(
            "admin:products_product_change",
            args=[
                obj.product.pk,
            ],
        )

        return format_html(
            '<a class="button" href="{}">'
            "→ رفتن به محصول"
            "</a>",
            url,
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
                "admin:products_product_change",
                args=[
                    obj.product.pk,
                ],
            )
        )

    def response_change(
        self,
        request,
        obj,
    ):

        return HttpResponseRedirect(
            reverse(
                "admin:products_product_change",
                args=[
                    obj.product.pk,
                ],
            )
        )

    def delete_model(
        self,
        request,
        obj,
    ):

        request._product_id = (
            obj.product_id
        )

        super().delete_model(
            request,
            obj,
        )

    def response_delete(
        self,
        request,
        obj_display,
        obj_id,
    ):

        return HttpResponseRedirect(
            reverse(
                "admin:products_product_change",
                args=[
                    request._product_id,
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

        return False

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
                    "products.delete_productimage",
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
                    "products.change_productimage",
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
                    "products.view_productimage",
                )
            )
        )

    def has_module_permission(
        self,
        request,
    ):

        return False
