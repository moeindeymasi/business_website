from django.contrib import (
    admin,
)

from django.utils.html import (
    format_html,
)

from common.mixins.admin import (
    JalaliDateAdminMixin,
)

from ..models.product_relations import (
    ProductImage,
    ProductVariant,
)

from ..models.options import (
    ProductOptionValue,
)

from ..models.specifications import (
    ProductSpecificationValue,
)

from .forms import (
    ProductVariantInlineForm,
    ProductVariantInlineFormSet
)

# =========================================================
# Product Image Inline
# =========================================================


class ProductImageInline(
    JalaliDateAdminMixin,
    admin.TabularInline,
):

    model = ProductImage

    extra = 0

    show_change_link = True

    fields = (
        "image_preview",
        "image",
        "option_value",
        "alt",
        "is_primary",
        # "display_is_primary",
        "jalali_created_date",
        "jalali_updated_date",
    )

    readonly_fields = (
        "image_preview",
        # "display_is_primary",
        "jalali_created_date",
        "jalali_updated_date",
    )

    # =====================================================
    # Is_primary Display
    # =====================================================

    @admin.display(
        description="وضعیت",
    )
    def display_is_primary(
        self,
        obj,
    ):

        if obj.is_primary:

            return format_html(
                '<span style="color: green; font-weight: bold;">عکس اصلی</span>'
            )

        return format_html(
            '<span style="color: red; font-weight: orange;">عکس معمولی</span>'
        )

    # =====================================================
    # Image Preview
    # =====================================================

    @admin.display(
        description="پیش نمایش",
    )
    def image_preview(
        self,
        obj,
    ):

        if obj.pk and obj.image:

            return format_html(
                '<img src="{}" width="120" '
                'style="border-radius:6px;">',
                obj.image.url,
            )

        return "-"

    # =====================================================
    # Permissions
    # =====================================================

    def has_add_permission(
        self,
        request,
        obj=None,
    ):

        return (
            request.user.is_superuser
            or (
                request.user.is_staff
                and request.user.has_perm(
                    "products.add_productimage",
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
                    "products.view_product",
                )
            )
        )


# =========================================================
# Product Variant Inline
# =========================================================

class ProductVariantInline(
    # admin.TabularInline,
    admin.StackedInline,
):

    model = ProductVariant

    form = ProductVariantInlineForm

    formset = ProductVariantInlineFormSet

    extra = 0

    show_change_link = True

    fields = (
        "option_values",
        "specification_values",
        "sku",
        "price",
        "display_final_price",
        "stock",
        "is_active",
        # "display_is_active",
    )

    readonly_fields = (
        "display_final_price",
        # "display_is_active",
    )

    filter_horizontal = (
        "option_values",
        "specification_values",
    )

    # =====================================================
    # Formset
    # =====================================================

    def get_formset(
        self,
        request,
        obj=None,
        **kwargs,
    ):

        formset = super().get_formset(
            request,
            obj,
            **kwargs,
        )

        original_init = (
            formset.form.__init__
        )

        product = obj

        def form_init(
            form_self,
            *args,
            **form_kwargs,
        ):

            original_init(
                form_self,
                *args,
                product=product,
                **form_kwargs,
            )

        formset.form.__init__ = (
            form_init
        )

        return formset

    # =====================================================
    # Price Display
    # =====================================================

    @admin.display(
        description="قیمت نهایی (با تخفیف محصولات)",
    )
    def display_final_price(
        self,
        obj,
    ):
        if obj.final_price is None:
            return "-"

        return f"{obj.final_price:,}"

    # =====================================================
    # Is_active Display
    # =====================================================

    @admin.display(
        description="وضعیت",
    )
    def display_is_active(
        self,
        obj,
    ):

        if obj.is_active:

            return format_html(
                '<span style="color: green; font-weight: bold;">فعال</span>'
            )

        return format_html(
            '<span style="color: red; font-weight: bold;">غیر فعال</span>'
        )

    # =====================================================
    # Permissions
    # =====================================================

    def has_add_permission(
        self,
        request,
        obj=None,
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
                    "products.view_product",
                )
            )
        )


# =========================================================
# Product Option Value Inline
# =========================================================

class ProductOptionValueInline(
    admin.TabularInline,
):

    model = ProductOptionValue

    extra = 0

    fields = (
        "value",
    )

    ordering = (
        "id",
    )

    # =====================================================
    # Permissions
    # =====================================================

    def has_add_permission(
        self,
        request,
        obj=None,
    ):

        return (
            request.user.is_superuser
            or (
                request.user.is_staff
                and request.user.has_perm(
                    "products.add_productoptionvalue",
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
                    "products.delete_productoptionvalue",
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
                    "products.change_productoptionvalue",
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
                    "products.view_productoption",
                )
            )
        )


# =========================================================
# Product Specification Value Inline
# =========================================================

class ProductSpecificationValueInline(
    admin.TabularInline,
):

    model = ProductSpecificationValue

    extra = 0

    fields = (
        "value",
    )

    ordering = (
        "id",
    )

    # =====================================================
    # Permissions
    # =====================================================

    def has_add_permission(
        self,
        request,
        obj=None,
    ):

        return (
            request.user.is_superuser
            or (
                request.user.is_staff
                and request.user.has_perm(
                    "products.add_productspecificationvalue",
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
                    "products.delete_productspecificationvalue",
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
                    "products.change_productspecificationvalue",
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
