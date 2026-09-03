from django.contrib import (
    admin,
)

from ..models import (
    OrderItem,
    PreInvoiceItem,
)

from django.utils.html import (
    format_html_join,
)


class PreInvoiceItemInline(
    admin.TabularInline,
):

    model = PreInvoiceItem

    extra = 0

    fields = (
        "display_product_product_name",
        "display_product_variant_option_values",
        "display_product_variant_sku",
        "quantity",
        "display_unit_price",
        "display_discount_amount",
        "display_total_price",
    )

    readonly_fields = (
        "display_product_product_name",
        "display_product_variant_option_values",
        "display_product_variant_sku",
        "quantity",
        "display_unit_price",
        "display_discount_amount",
        "display_total_price",
    )

    # =====================================================
    # Price Displays
    # =====================================================

    @admin.display(
        description="قیمت واحد (تومان)",
    )
    def display_unit_price(
        self,
        obj,
    ):
        if obj.unit_price is None:
            return "-"

        return f"{obj.unit_price:,}"

    @admin.display(
        description="مبلغ تخفیف (تومان)",
    )
    def display_discount_amount(
        self,
        obj,
    ):
        if obj.discount_amount is None:
            return "-"

        return f"{obj.discount_amount:,}"

    @admin.display(
        description="قیمت کل (تومان)",
    )
    def display_total_price(
        self,
        obj,
    ):
        if obj.total_price is None:
            return "-"

        return f"{obj.total_price:,}"

    # =====================================================
    # Display Snapshot Fields
    # =====================================================

    @admin.display(
        description="نام محصول",
    )
    def display_product_product_name(
        self,
        obj,
    ):
        return obj.product_snapshot.product_name

    @admin.display(
        description="خصوصیات محصول",
    )
    def display_product_variant_option_values(
        self,
        obj,
    ):
        option_values = (
            obj.product_snapshot
            .variant_option_values
        )

        if not option_values:
            return "-"

        return format_html_join(
            "",
            "<div><strong>{}:</strong> {}</div>",
            (
                (
                    option_value["option"],
                    option_value["value"],
                )
                for option_value in option_values
            ),
        )

    @admin.display(
        description="sku",
    )
    def display_product_variant_sku(
        self,
        obj,
    ):
        return obj.product_snapshot.variant_sku

    # =====================================================
    # Permissions
    # =====================================================

    def has_add_permission(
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


class OrderItemInline(
    admin.TabularInline,
):

    model = OrderItem

    extra = 0

    fields = (
        "display_product_product_name",
        "display_product_variant_option_values",
        "display_product_variant_sku",
        "quantity",
        "display_unit_price",
        "display_discount_amount",
        "display_total_price",
    )

    readonly_fields = (
        "display_product_product_name",
        "display_product_variant_option_values",
        "display_product_variant_sku",
        "quantity",
        "display_unit_price",
        "display_discount_amount",
        "display_total_price",
    )

    # =====================================================
    # Price Displays
    # =====================================================

    @admin.display(
        description="قیمت واحد (تومان)",
    )
    def display_unit_price(
        self,
        obj,
    ):
        if obj.unit_price is None:
            return "-"

        return f"{obj.unit_price:,}"

    @admin.display(
        description="مبلغ تخفیف (تومان)",
    )
    def display_discount_amount(
        self,
        obj,
    ):
        if obj.discount_amount is None:
            return "-"

        return f"{obj.discount_amount:,}"

    @admin.display(
        description="قیمت کل (تومان)",
    )
    def display_total_price(
        self,
        obj,
    ):
        if obj.total_price is None:
            return "-"

        return f"{obj.total_price:,}"

    # =====================================================
    # Display Snapshot Fields
    # =====================================================

    @admin.display(
        description="نام محصول",
    )
    def display_product_product_name(
        self,
        obj,
    ):
        return obj.product_snapshot.product_name

    @admin.display(
        description="خصوصیات محصول",
    )
    def display_product_variant_option_values(
        self,
        obj,
    ):
        option_values = (
            obj.product_snapshot
            .variant_option_values
        )

        if not option_values:
            return "-"

        return format_html_join(
            "",
            "<div><strong>{}:</strong> {}</div>",
            (
                (
                    option_value["option"],
                    option_value["value"],
                )
                for option_value in option_values
            ),
        )

    @admin.display(
        description="sku",
    )
    def display_product_variant_sku(
        self,
        obj,
    ):
        return obj.product_snapshot.variant_sku

    # =====================================================
    # Permissions
    # =====================================================

    def has_add_permission(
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
                    "orders.view_order",
                )
            )
        )
