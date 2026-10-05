from urllib.parse import (
    urlencode,
)

from django.contrib import (
    admin,
)

from django.contrib import (
    messages,
)

from django.shortcuts import (
    redirect,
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

from ..models.products import (
    Product,
)

from ..models.product_relations import (
    ProductImage,
    ProductVariant,
    ProductReview,
    ProductQuestion,
)

from .inlines import (
    ProductImageInline,
    ProductVariantInline,
)

from .filters import (
    ProductOptionFilter,
)


# =========================================================
# Product Admin
# =========================================================

@admin.register(Product)
class ProductAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "PRODUCT"

    list_display = (
        "id",
        "title",
        "image_preview",
        "display_is_active",
        "review_count",
        "question_count",
        "jalali_created_date",
    )

    search_fields = (
        "title",
        "short_description",
        "description",
        "variants__sku",
        "variants__option_values__value",
    )

    list_filter = (
        "is_active",
        "categories",
        ProductOptionFilter,
    )

    ordering = (
        "-created_date",
    )

    readonly_fields = (
        "slug",
        "jalali_created_date",
        "jalali_updated_date",
        "image_preview",
        "large_image_preview",
        "reviews_list_button",
        "questions_list_button",
        "review_count",
        "question_count",
        "activate_deactivate_product_button",
        "display_is_active",
    )

    filter_horizontal = (
        "categories",
        "options",
        "specifications",
    )

    inlines = (
        ProductImageInline,
        ProductVariantInline,
    )

    actions = (
        "apply_automatic_discount",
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

            links = ()

            if request.user.has_perm(
                "products.change_product"
            ):
                links += (
                    "activate_deactivate_product_button",
                )

            fields = [
                (
                    "دسته بندی",
                    {
                        "fields": (
                            "categories",
                        )
                    },
                ),
                (
                    "گزینه های محصول",
                    {
                        "fields": (
                            "options",
                        )
                    },
                ),
                (
                    "مشخصات محصول",
                    {
                        "fields": (
                            "specifications",
                        )
                    },
                ),
                (
                    "اطلاعات",
                    {
                        "fields": (
                            "slug",
                            "display_is_active",
                            "large_image_preview",
                        )
                    },
                ),
                (
                    "عنوان و متن",
                    {
                        "fields": (
                            "title",
                            "short_description",
                            "description",
                        )
                    },
                ),
                (
                    "نظرات و پرسش‌ها",
                    {
                        "fields": (
                            "review_count",
                            "question_count",
                            "reviews_list_button",
                            "questions_list_button",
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

        return (
            (
                "دسته بندی",
                {
                    "fields": (
                        "categories",
                    )
                },
            ),
            (
                "گزینه های محصول",
                {
                    "fields": (
                        "options",
                    )
                },
            ),
            (
                "مشخصات محصول",
                {
                    "fields": (
                        "specifications",
                    )
                },
            ),
            (
                "اطلاعات",
                {
                    "fields": (
                        "display_is_active",
                    )
                },
            ),
            (
                "عنوان و متن",
                {
                    "fields": (
                        "title",
                        "short_description",
                        "description",
                    )
                },
            ),
        )

    # =====================================================
    # Displays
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
    # Actions
    # =====================================================

    @admin.action(
        description=(
            "اعمال تخفیف خودکار روی محصولات انتخاب‌شده"
        )
    )
    def apply_automatic_discount(
        self,
        request,
        queryset,
    ):

        product_ids = list(
            queryset.values_list(
                "id",
                flat=True,
            )
        )

        if not product_ids:

            self.message_user(
                request,
                (
                    "هیچ محصولی انتخاب نشده است."
                ),
                level=messages.ERROR,
            )

            return

        # ---------------------------------------------
        # ذخیره محصولات انتخاب‌شده
        # ---------------------------------------------

        request.session[
            "automatic_discount_product_ids"
        ] = product_ids

        request.session.modified = True

        # ---------------------------------------------
        # رفتن به فرم تخفیف
        # ---------------------------------------------

        return redirect(
            reverse(
                "admin:discounts_automaticdiscount_apply"
            )
        )

    # =====================================================
    # Review Count
    # =====================================================

    @admin.display(
        description="تعداد نظرات",
        ordering="reviews__count",
    )
    def review_count(
        self,
        obj,
    ):

        return obj.reviews.count()

    # =====================================================
    # Question Count
    # =====================================================

    @admin.display(
        description="تعداد سوالات",
        ordering="questions__count",
    )
    def question_count(
        self,
        obj,
    ):

        return obj.questions.count()

    # =====================================================
    # Activate Product
    # =====================================================

    def activate_product(
        self,
        request,
        pk,
    ):

        product = get_object_or_404(
            Product,
            pk=pk,
        )

        old = product.is_active

        product.activate()

        log_admin(
            event="PRODUCT_ACTIVATED",
            request=request,
            user=request.user,
            object_id=product.pk,
            object_repr=str(product),
            changes={
                "is_active": {
                    "old": old,
                    "new": product.is_active,
                }
            },
        )

        messages.success(
            request,
            "محصول با موفقیت فعال شد.",
        )

        return HttpResponseRedirect(
            reverse(
                "admin:products_product_change",
                args=[product.pk],
            )
        )

    # =====================================================
    # Deactivate Product
    # =====================================================

    def deactivate_product(
        self,
        request,
        pk,
    ):

        product = get_object_or_404(
            Product,
            pk=pk,
        )

        old = product.is_active

        product.deactivate()

        log_admin(
            event="PRODUCT_DEACTIVATED",
            request=request,
            user=request.user,
            object_id=product.pk,
            object_repr=str(product),
            changes={
                "is_active": {
                    "old": old,
                    "new": product.is_active,
                }
            },
        )

        messages.success(
            request,
            "محصول با موفقیت غیرفعال شد.",
        )

        return HttpResponseRedirect(
            reverse(
                "admin:products_product_change",
                args=[product.pk],
            )
        )

    # =====================================================
    # Custom URLs
    # =====================================================

    def get_urls(self):

        urls = super().get_urls()

        custom_urls = [
            path(
                "<int:pk>/activate/",
                self.admin_site.admin_view(
                    self.activate_product
                ),
                name="products_product_activate",
            ),
            path(
                "<int:pk>/deactivate/",
                self.admin_site.admin_view(
                    self.deactivate_product
                ),
                name="products_product_deactivate",
            ),
        ]

        return custom_urls + urls

    # =====================================================
    # Buttons
    # =====================================================

    @admin.display(
        description="مدیریت محصول",
    )
    def activate_deactivate_product_button(
        self,
        obj,
    ):

        if obj is None:
            return "-"

        if obj.is_active:

            url = reverse(
                "admin:products_product_deactivate",
                args=[obj.pk],
            )

            return format_html(
                '<span style="background-color:green;font-weight:bold;'
                'color: white; padding : 3px; border-radius: 3px;">'
                'فعال'
                '</span> | '
                '<a class="button" style="background-color:red;"'
                'href="{}">'
                "غیر فعال کردن محصول"
                "</a>",
                url,
            )

        url = reverse(
            "admin:products_product_activate",
            args=[obj.pk],
        )

        return format_html(
            '<span style="background-color:red;font-weight:bold;'
            'color: white; padding : 3px; border-radius: 3px;">'
            'غیر فعال'
            '</span> | '
            '<a class="button" style="background-color:green;"'
            'href="{}">'
            "فعال کردن محصول"
            "</a>",
            url,
        )

    @admin.display(
        description="نظرات محصول",
    )
    def reviews_list_button(
        self,
        obj,
    ):

        if not obj or not obj.pk:

            return "-"

        url = reverse(
            "admin:products_productreview_changelist",
        )

        query = urlencode(
            {
                "product__id": obj.pk,
            }
        )

        return format_html(
            '<a class="button" href="{}?{}">'
            "مشاهده و مدیریت نظرات این محصول"
            "</a>",
            url,
            query,
        )

    @admin.display(
        description="پرسش‌های محصول",
    )
    def questions_list_button(
        self,
        obj,
    ):

        if not obj or not obj.pk:

            return "-"

        url = reverse(
            "admin:products_productquestion_changelist",
        )

        query = urlencode(
            {
                "product__id": obj.pk,
            }
        )

        return format_html(
            '<a class="button" href="{}?{}">'
            "مشاهده و مدیریت پرسش‌های این محصول"
            "</a>",
            url,
            query,
        )

    # =====================================================
    # Image Preview
    # =====================================================

    @admin.display(
        description="عکس اصلی",
    )
    def image_preview(
        self,
        obj,
    ):

        image = obj.primary_image

        if not image:

            return "-"

        return format_html(
            '<img src="{}" width="80" '
            'style="border-radius:6px;">',
            image.image.url,
        )

    @admin.display(
        description="عکس اصلی",
    )
    def large_image_preview(
        self,
        obj,
    ):

        image = obj.primary_image

        if not image:

            return "-"

        return format_html(
            """
            <a href="{0}" target="_blank">
                <img
                    src="{0}"
                    width="240"
                    style="
                        border:1px solid #ddd;
                        border-radius:8px;
                    "
                >
            </a>
            """,
            image.image.url,
        )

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
            ProductImage._meta.verbose_name
        )

        perms_needed.discard(
            ProductVariant._meta.verbose_name
        )

        perms_needed.discard(
            ProductReview._meta.verbose_name
        )

        perms_needed.discard(
            ProductQuestion._meta.verbose_name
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
                    "products.add_product",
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
                    "products.delete_product",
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
                    "products.change_product",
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

    def has_module_permission(
        self,
        request,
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
