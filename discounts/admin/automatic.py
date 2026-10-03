from urllib.parse import (
    urlencode,
)

from django.db import (
    transaction,
)

from django.template.response import (
    TemplateResponse,
)

from django.contrib import (
    admin,
)

from django.shortcuts import (
    redirect
)

from django.contrib import (
    messages,
)

from django.http import (
    HttpResponseRedirect,
)

from django.shortcuts import (
    get_object_or_404,
)

from django.urls import (
    reverse,
    path,
)

from common.utils.logger import (
    log_admin,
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

from ..forms import (
    AutomaticDiscountForm,
)

from common.utils.date import (
    to_jalali,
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
        "display_discount_percent",
        "display_max_discount_amount",
        "display_is_active",
        "products_count",
        "display_start",
        "display_end",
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
        "display_start",
        "display_end",
        "display_is_active",
        "jalali_created_date",
        "jalali_updated_date",
        "activate_deactivate_automatic_discount_button",
    )

    form = AutomaticDiscountForm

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
            "discounts.change_automaticdiscount"
        ):
            links += (
                "activate_deactivate_automatic_discount_button",
            )

        fields = [
            (
                "اطلاعات",
                {
                    "fields": (
                        "title",
                        "discount_percent",
                        "max_discount_amount",
                        "display_is_active",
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
        description="حداکثر مبلغ تخفیف (تومان)",
    )
    def display_max_discount_amount(
        self,
        obj,
    ):
        if obj.max_discount_amount is None:
            return "-"

        return f"{obj.max_discount_amount:,}"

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

                    AutomaticDiscountService.sync_products_with_strategy(
                        products,
                        logger=log_admin,
                        log_context={
                            "request": request,
                            "user": request.user,
                        }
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
            "admin/automatic_discount_apply.html",
            context,
        )

    # =====================================================
    # Activate Discount
    # =====================================================

    def activate_automatic_discount(
        self,
        request,
        pk,
    ):

        automatic_discount = get_object_or_404(
            AutomaticDiscount,
            pk=pk,
        )

        old = automatic_discount.is_active

        automatic_discount.activate()

        products = (
            Product.objects
            .filter(
                automatic_discount=automatic_discount,
            )
            .prefetch_related(
                "variants",
            )
        )

        AutomaticDiscountService.sync_products_with_strategy(
            products=products,
            logger=log_admin,
            log_context={
                "request": request,
                "user": request.user,
            }
        )

        log_admin(
            event="AUTOMATIC_DISCOUNT_ACTIVATED",
            request=request,
            user=request.user,
            object_id=automatic_discount.pk,
            object_repr=str(automatic_discount),
            changes={
                "is_active": {
                    "old": old,
                    "new": automatic_discount.is_active,
                }
            },
        )

        messages.success(
            request,
            "تخفیف خودکار با موفقیت فعال شد.",
        )

        return HttpResponseRedirect(
            reverse(
                "admin:discounts_automaticdiscount_change",
                args=[automatic_discount.pk],
            )
        )

    # =====================================================
    # Deactivate Discount
    # =====================================================

    def deactivate_automatic_discount(
        self,
        request,
        pk,
    ):

        automatic_discount = get_object_or_404(
            AutomaticDiscount,
            pk=pk,
        )

        old = automatic_discount.is_active

        automatic_discount.deactivate()

        products = (
            Product.objects
            .filter(
                automatic_discount=automatic_discount,
            )
            .prefetch_related(
                "variants",
            )
        )

        AutomaticDiscountService.remove_from_products_with_strategy(
            products=products,
            logger=log_admin,
            log_context={
                "request": request,
                "user": request.user,
            }
        )

        log_admin(
            event="AUTOMATIC_DISCOUNT_DEACTIVATED",
            request=request,
            user=request.user,
            object_id=automatic_discount.pk,
            object_repr=str(automatic_discount),
            changes={
                "is_active": {
                    "old": old,
                    "new": automatic_discount.is_active,
                }
            },
        )

        messages.success(
            request,
            "تخفیف خودکار با موفقیت غیرفعال شد.",
        )

        return HttpResponseRedirect(
            reverse(
                "admin:discounts_automaticdiscount_change",
                args=[automatic_discount.pk],
            )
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
            path(
                "<int:pk>/activate/",
                self.admin_site.admin_view(
                    self.activate_automatic_discount
                ),
                name="discounts_automatic_discount_activate",
            ),
            path(
                "<int:pk>/deactivate/",
                self.admin_site.admin_view(
                    self.deactivate_automatic_discount
                ),
                name="discounts_automatic_discount_deactivate",
            ),

        ]

        return custom_urls + urls

    # =====================================================
    # Buttons
    # =====================================================

    @admin.display(
        description="مدیریت حساب",
    )
    def activate_deactivate_automatic_discount_button(
        self,
        obj,
    ):

        if obj is None:
            return "-"

        if obj.is_active:

            url = reverse(
                "admin:discounts_automatic_discount_deactivate",
                args=[obj.pk],
            )

            return format_html(
                '<span style="background-color:green;font-weight:bold;'
                'color: white; padding : 3px; border-radius: 3px;">'
                'فعال'
                '</span> | '
                '<a class="button" style="background-color:red;"'
                'href="{}">'
                "غیر فعال کردن تخفیف خودکار"
                "</a>",
                url,
            )

        url = reverse(
            "admin:discounts_automatic_discount_activate",
            args=[obj.pk],
        )

        return format_html(
            '<span style="background-color:red;font-weight:bold;'
            'color: white; padding : 3px; border-radius: 3px;">'
            'غیر فعال'
            '</span> | '
            '<a class="button" style="background-color:green;"'
            'href="{}">'
            "فعال کردن تخفیف خودکار"
            "</a>",
            url,
        )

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

        AutomaticDiscountService.sync_products_with_strategy(
            products,
            logger=log_admin,
            log_context={
                "request": request,
                "user": request.user,
            }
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

        AutomaticDiscountService.remove_from_products_with_strategy(
            products,
            logger=log_admin,
            log_context={
                "request": request,
                "user": request.user,
            }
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

        AutomaticDiscountService.remove_from_products_with_strategy(
            products,
            logger=log_admin,
            log_context={
                "request": request,
                "user": request.user,
            }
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
