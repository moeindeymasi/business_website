from urllib.parse import (
    urlencode,
)

from django.db import (
    transaction,
)

from django.template.response import (
    TemplateResponse,
)

from django.db.models import (
    Count,
)

from django.contrib import (
    admin,
)

from django.contrib import (
    messages,
)

from django.conf import (
    settings,
)

from django.shortcuts import (
    redirect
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

from discounts.forms import (
    AutomaticDiscountApplyForm,
)

from discounts.models import (
    AutomaticDiscount,
)

from discounts.services.automatic_discount import (
    AutomaticDiscountService,
)

from products.models import (
    Product,
)

from ..tasks import (
    sync_products_discount,
    refresh_products_price
)


# =========================================================
# Automatic Discount Admin
# =========================================================

@admin.register(
    AutomaticDiscount
)
class AutomaticDiscountAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "AUTOMATIC_DISCOUNT"

    list_display = (
        "id",
        "title",
        "discount_percent_display",
        "max_discount_amount",
        "is_active",
        "products_count",
        "start",
        "end",
    )

    list_filter = (
        "is_active",
        "start",
        "end",
    )

    search_fields = (
        "title",
        "products__title",
    )

    ordering = (
        "-start",
    )

    readonly_fields = (
        "products_count",
        "products_list_button",
        "jalali_updated_date",
        "jalali_updated_date",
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
                        "title",
                        "discount_percent",
                        "max_discount_amount",
                        "is_active",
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
                "محصولات",
                {
                    "fields": (
                        "products_count",
                        "products_list_button",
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
    # Apply To Products View
    # =====================================================

    def apply_to_products_view(
        self,
        request,
    ):

        product_ids = request.session.get(
            "automatic_discount_product_ids",
            [],
        )

        if not product_ids:

            self.message_user(
                request,
                (
                    "هیچ محصولی برای اعمال "
                    "تخفیف انتخاب نشده است."
                ),
                level=messages.ERROR,
            )

            return redirect(
                "admin:products_product_changelist"
            )

        products = (
            Product.objects
            .filter(
                id__in=product_ids,
            )
            .prefetch_related(
                "categories",
                "variants",
            )
            .order_by(
                "title",
            )
        )

        # ============================================
        # محصولات انتخاب‌شده برای Preview
        # ============================================

        selected_products = list(
            products
        )

        preview_products = (
            selected_products[:20]
        )

        selected_count = len(
            selected_products
        )

        remaining_count = max(
            selected_count - 20,
            0,
        )

        # ============================================
        # POST
        # ============================================

        if request.method == "POST":

            form = AutomaticDiscountApplyForm(
                request.POST,
                products=products,
            )

            if form.is_valid():

                with transaction.atomic():

                    discount = form.save()

                    products.update(
                        automatic_discount=discount
                    )

                    products = (
                        Product.objects
                        .filter(
                            id__in=product_ids,
                        )
                        .prefetch_related(
                            "variants",
                        )
                    )

                    variants_count = (
                        products
                        .aggregate(
                            count=Count("variants")
                        )
                        ["count"]
                    )

                    if variants_count > settings.AUTOMATIC_DISCOUNT_CELERY_THRESHOLD:

                        transaction.on_commit(
                            lambda: sync_products_discount.delay(
                                product_ids
                            )
                        )

                    else:

                        AutomaticDiscountService.sync_products(
                            products,
                            logger=log_admin,
                        )

                request.session.pop(
                    "automatic_discount_product_ids",
                    None,
                )

                self.message_user(
                    request,
                    (
                        "تخفیف خودکار با موفقیت "
                        "روی محصولات انتخاب‌شده اعمال شد."
                    ),
                    level=messages.SUCCESS,
                )

                return redirect(
                    "admin:discounts_automaticdiscount_changelist"
                )

        else:

            form = AutomaticDiscountApplyForm(
                products=products,
            )

        context = {
            **self.admin_site.each_context(
                request
            ),

            "title": (
                "اعمال تخفیف خودکار روی محصولات"
            ),

            "form": form,

            # فقط برای نمایش
            "products": preview_products,

            "selected_count": selected_count,

            "remaining_count": remaining_count,

            "opts": (
                AutomaticDiscount._meta
            ),
        }

        return TemplateResponse(
            request,
            "admin/discounts/"
            "automatic_discount_apply.html",
            context,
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
                "apply-to-products/",
                self.admin_site.admin_view(
                    self.apply_to_products_view
                ),
                name=(
                    "discounts_automaticdiscount_apply"
                ),
            ),

        ]

        return custom_urls + urls

    # =====================================================
    # Buttons
    # =====================================================

    @admin.display(
        description="محصولات تخفیف",
    )
    def products_list_button(
        self,
        obj,
    ):

        if not obj or not obj.pk:

            return "-"

        url = reverse(
            "admin:products_product_changelist"
        )

        query = urlencode(
            {
                "automatic_discount__id": obj.pk,
            }
        )

        return format_html(
            '<a class="button" href="{}?{}">'
            "مشاهده و مدیریت محصولات این تخفیف"
            "</a>",
            url,
            query,
        )

    # =====================================================
    # Save Model
    # =====================================================

    def save_model(
        self,
        request,
        obj,
        form,
        change,
    ):

        super().save_model(
            request,
            obj,
            form,
            change,
        )

        # ---------------------------------------------
        # بعد از تغییر تخفیف
        # ---------------------------------------------

        products = (
            obj.products
            .prefetch_related(
                "variants",
            )
        )

        variants_count = (
            products
            .aggregate(
                count=Count("variants")
            )
            ["count"]
        )

        if variants_count > settings.AUTOMATIC_DISCOUNT_CELERY_THRESHOLD:

            product_ids = list(
                products.values_list(
                    "id",
                    flat=True,
                )
            )

            transaction.on_commit(
                lambda: sync_products_discount.delay(
                    product_ids
                )
            )

        else:

            AutomaticDiscountService.sync_products(
                products,
                logger=log_admin,
            )

    # =====================================================
    # Delete Model
    # =====================================================

    def delete_model(
        self,
        request,
        obj,
    ):

        products = (
            obj.products
            .prefetch_related(
                "variants",
            )
        )

        variants_count = (
            products
            .aggregate(
                count=Count("variants")
            )
            ["count"]
        )

        if variants_count > settings.AUTOMATIC_DISCOUNT_CELERY_THRESHOLD:

            product_ids = list(
                products.values_list(
                    "id",
                    flat=True,
                )
            )

            transaction.on_commit(
                lambda: refresh_products_price.delay(
                    product_ids
                )
            )

        else:

            AutomaticDiscountService.remove_from_products(
                products,
                logger=log_admin,
            )

        super().delete_model(
            request,
            obj,
        )

    # =====================================================
    # Delete Queryset
    # =====================================================

    def delete_queryset(
        self,
        request,
        queryset,
    ):

        products = (
            Product.objects
            .filter(
                automatic_discount__in=queryset,
            )
            .prefetch_related(
                "variants",
            )
            .distinct()
        )

        variants_count = (
            products
            .aggregate(
                count=Count("variants")
            )
            ["count"]
        )

        if variants_count > settings.AUTOMATIC_DISCOUNT_CELERY_THRESHOLD:

            product_ids = list(
                products.values_list(
                    "id",
                    flat=True,
                )
            )

            transaction.on_commit(
                lambda: refresh_products_price.delay(
                    product_ids
                )
            )

        else:

            AutomaticDiscountService.remove_from_products(
                products,
                logger=log_admin,
            )

        super().delete_queryset(
            request,
            queryset,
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

        return True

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
                    "discounts.change_automaticdiscount"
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
                    "discounts.view_automaticdiscount"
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
                    "discounts.view_automaticdiscount"
                )
            )
        )
