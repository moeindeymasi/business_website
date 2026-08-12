from urllib.parse import (
    urlencode,
)

from django import forms
from django.contrib import admin
from django.contrib.admin import (
    display,
)
from django.shortcuts import (
    redirect,
)
from django.core.exceptions import (
    ValidationError,
)
from django.forms.models import (
    BaseInlineFormSet,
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

from .models import (
    ProductCategory,
    Product,
    ProductImage,
    ProductOption,
    ProductOptionValue,
    ProductVariant,
    ProductReview,
    ProductQuestion,
    ProductQuestionReply,
)


# =========================================================
# Product Category
# =========================================================

@admin.register(ProductCategory)
class ProductCategoryAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "PRODUCT_CATEGORY"

    list_display = (
        "id",
        "name",
        "slug",
    )

    search_fields = (
        "name",
        "slug",
    )

    ordering = (
        "name",
    )

    readonly_fields = (
        "slug",
        "jalali_created_date",
        "jalali_updated_date",
    )

    fieldsets = (
        (
            "اطلاعات",
            {
                "fields": (
                    "name",
                    "slug",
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
    # Fields on Add
    # =====================================================

    def get_fieldsets(
        self,
        request,
        obj=None,
    ):

        if obj is None:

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

        return super().get_fieldsets(
            request,
            obj,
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
                    "products.add_productcategory",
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
                    "products.delete_productcategory",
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
                    "products.change_productcategory",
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
                    "products.view_productcategory",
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
                    "products.view_productcategory",
                )
            )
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
        "alt",
        "is_primary",
        "jalali_created_date",
        "jalali_updated_date",
    )

    readonly_fields = (
        "image_preview",
        "jalali_created_date",
        "jalali_updated_date",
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
                    "products.view_productimage",
                )
            )
        )


# =========================================================
# Product Variant Form
# =========================================================

class ProductVariantInlineForm(
    forms.ModelForm,
):

    class Meta:

        model = ProductVariant

        fields = (
            "option_values",
            "sku",
            "price",
            "stock",
            "is_active",
        )

    # =====================================================
    # Init
    # =====================================================

    def __init__(
        self,
        *args,
        product=None,
        **kwargs,
    ):

        super().__init__(
            *args,
            **kwargs,
        )

        self.product = product

        self.fields[
            "option_values"
        ].queryset = (
            ProductOptionValue.objects.none()
        )

        if not product:

            return

        self.fields[
            "option_values"
        ].queryset = (
            ProductOptionValue.objects
            .filter(
                option__products=product,
            )
            .select_related(
                "option",
            )
            .order_by(
                "option__name",
                "id",
            )
        )

    # =====================================================
    # Option Values Validation
    # =====================================================

    def clean_option_values(
        self,
    ):

        values = self.cleaned_data.get(
            "option_values"
        )

        if not values:

            return values

        values = list(
            values
        )

        # -----------------------------------------------
        # هر Option فقط یک Value
        # -----------------------------------------------

        option_ids = [
            value.option_id
            for value in values
        ]

        if len(option_ids) != len(
            set(option_ids)
        ):

            raise ValidationError(
                "از هر گزینه فقط می‌توانید "
                "یک مقدار انتخاب کنید."
            )

        # -----------------------------------------------
        # بررسی تعلق Value به Product
        # -----------------------------------------------

        if self.product:

            valid_value_ids = set(
                ProductOptionValue.objects
                .filter(
                    option__products=self.product,
                )
                .values_list(
                    "id",
                    flat=True,
                )
            )

            selected_ids = {
                value.id
                for value in values
            }

            if not selected_ids.issubset(
                valid_value_ids
            ):

                raise ValidationError(
                    "یکی از مقادیر انتخاب‌شده "
                    "برای این محصول قابل استفاده نیست."
                )

        return values

    # =====================================================
    # Validation
    # =====================================================

    def clean(
        self,
    ):

        cleaned_data = (
            super().clean()
        )

        if not self.product:

            return cleaned_data

        option_values = (
            cleaned_data.get(
                "option_values"
            )
        )

        if option_values is None:

            return cleaned_data

        selected_ids = {
            value.id
            for value in option_values
        }

        # -----------------------------------------------
        # جلوگیری از Variant تکراری
        # -----------------------------------------------

        existing_variants = (
            ProductVariant.objects
            .filter(
                product=self.product,
            )
            .exclude(
                pk=self.instance.pk,
            )
        )

        for variant in existing_variants:

            existing_ids = set(
                variant.option_values
                .values_list(
                    "id",
                    flat=True,
                )
            )

            if (
                existing_ids
                == selected_ids
            ):

                raise ValidationError(
                    "این ترکیب از گزینه‌ها "
                    "قبلاً برای این محصول ساخته شده است."
                )

        return cleaned_data


# =========================================================
# Variant Inline FormSet
# =========================================================

class ProductVariantInlineFormSet(
    BaseInlineFormSet,
):

    # =====================================================
    # Validation
    # =====================================================

    def clean(
        self,
    ):

        super().clean()

        if any(
            self.errors
        ):

            return

        combinations = set()

        for form in self.forms:

            if not hasattr(
                form,
                "cleaned_data",
            ):

                continue

            if not form.cleaned_data:

                continue

            if form.cleaned_data.get(
                "DELETE"
            ):

                continue

            option_values = (
                form.cleaned_data.get(
                    "option_values"
                )
            )

            if option_values is None:

                continue

            combination = tuple(
                sorted(
                    value.id
                    for value in option_values
                )
            )

            if combination in combinations:

                raise ValidationError(
                    "یک ترکیب از گزینه‌ها "
                    "در Variantهای این محصول "
                    "تکراری است."
                )

            combinations.add(
                combination
            )


# =========================================================
# Product Variant Inline
# =========================================================

class ProductVariantInline(
    admin.TabularInline,
):

    model = ProductVariant

    form = ProductVariantInlineForm

    formset = ProductVariantInlineFormSet

    extra = 0

    show_change_link = True

    fields = (
        "option_values",
        "sku",
        "price",
        "stock",
        "is_active",
    )

    filter_horizontal = (
        "option_values",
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
                    "products.view_productvariant",
                )
            )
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
        "is_active",
        "review_count",
        "question_count",
        "jalali_created_date",
    )

    search_fields = (
        "title",
        "short_description",
        "description",
    )

    list_filter = (
        "is_active",
        "categories",
        "options",
    )

    ordering = (
        "-created_date",
    )

    filter_horizontal = (
        "categories",
        "options",
    )

    inlines = (
        ProductImageInline,
        ProductVariantInline,
    )

    readonly_fields = (
        "slug",
        "jalali_created_date",
        "jalali_updated_date",
        "image_preview",
        "large_image_preview",
        "reviews_admin_link",
        "questions_admin_link",
        "review_count",
        "question_count",
    )

    fieldsets = (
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
            "اطلاعات",
            {
                "fields": (
                    "slug",
                    "is_active",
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
                    "reviews_admin_link",
                    "questions_admin_link",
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
    # Fields on Add
    # =====================================================

    def get_fieldsets(
        self,
        request,
        obj=None,
    ):

        if obj is None:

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
                    "اطلاعات",
                    {
                        "fields": (
                            "is_active",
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

        return super().get_fieldsets(
            request,
            obj,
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

    # =====================================================
    # Large Image Preview
    # =====================================================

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
    # Reviews Link
    # =====================================================

    @admin.display(
        description="نظرات محصول",
    )
    def reviews_admin_link(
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
                "product__id__exact": obj.pk,
            }
        )

        return format_html(
            '<a class="button" href="{}?{}">'
            "مشاهده و مدیریت نظرات این محصول"
            "</a>",
            url,
            query,
        )

    # =====================================================
    # Questions Link
    # =====================================================

    @admin.display(
        description="پرسش‌های محصول",
    )
    def questions_admin_link(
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
                "product__id__exact": obj.pk,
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
        "back_to_product",
    )

    fieldsets = (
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
                    "back_to_product",
                )
            },
        ),
    )

    # =====================================================
    # Product Link
    # =====================================================

    @admin.display(
        description="لینک محصول",
    )
    def back_to_product(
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
    # Fields on Add
    # =====================================================

    def get_fieldsets(
        self,
        request,
        obj=None,
    ):

        if obj is None:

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

        return super().get_fieldsets(
            request,
            obj,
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
                    "products.view_productoptionvalue",
                )
            )
        )


# =========================================================
# Product Option Admin
# =========================================================

@admin.register(ProductOption)
class ProductOptionAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "PRODUCT_OPTION"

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
        "jalali_created_date",
        "jalali_updated_date",
    )

    inlines = (
        ProductOptionValueInline,
    )

    fieldsets = (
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

    # =====================================================
    # Counts
    # =====================================================

    @admin.display(
        description="تعداد مقادیر",
    )
    def values_count(
        self,
        obj,
    ):

        return obj.values.count()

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
            ProductOptionValue._meta.verbose_name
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
                    "products.add_productoption",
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
                    "products.delete_productoption",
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
                    "products.change_productoption",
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

    def has_module_permission(
        self,
        request,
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


# =========================================================
# Product Review
# =========================================================

@admin.register(ProductReview)
class ProductReviewAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "PRODUCT_REVIEW"

    list_display = (
        "id",
        "product",
        "user",
        "rating_display",
        "is_approved",
        "like_count",
        "dislike_count",
        "jalali_created_date",
    )

    list_filter = (
        "product",
        "is_approved",
        "rating",
        "created_at",
    )

    search_fields = (
        "product__title",
        "user__email",
        "comment",
    )

    ordering = (
        "-created_at",
    )

    readonly_fields = (
        "product",
        "user",
        "rating",
        "comment",
        "like_count",
        "dislike_count",
        "jalali_created_date",
        "jalali_updated_date",
    )

    list_editable = (
        "is_approved",
    )

    fieldsets = (
        (
            "اطلاعات نظر",
            {
                "fields": (
                    "product",
                    "user",
                    "rating",
                    "comment",
                )
            },
        ),
        (
            "واکنش‌ها",
            {
                "fields": (
                    "like_count",
                    "dislike_count",
                )
            },
        ),
        (
            "وضعیت",
            {
                "fields": (
                    "is_approved",
                )
            },
        ),
        (
            "تاریخ‌ها",
            {
                "fields": (
                    "jalali_created_date",
                    "jalali_updated_date",
                )
            },
        ),
    )

    # =====================================================
    # Rating
    # =====================================================

    @admin.display(
        description="امتیاز",
        ordering="rating",
    )
    def rating_display(
        self,
        obj,
    ):

        return (
            f"{obj.rating} / 5"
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

        return False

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
                    "products.change_productreview",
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
                    "products.view_productreview",
                )
            )
        )

    def has_module_permission(
        self,
        request,
    ):

        return False


# =========================================================
# Product Question
# =========================================================

@admin.register(
    ProductQuestion,
)
class ProductQuestionAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "PRODUCT_QUESTION"

    list_display = (
        "id",
        "product",
        "user",
        "status",
        "replies_count",
        "like_count",
        "dislike_count",
        "jalali_created_date",
    )

    list_filter = (
        "product",
        "status",
        "created_at",
    )

    search_fields = (
        "content",
        "product__title",
        "user__email",
    )

    ordering = (
        "-created_at",
    )

    readonly_fields = (
        "product",
        "user",
        "content",
        "status",
        "replies_count",
        "like_count",
        "dislike_count",
        "jalali_created_date",
        "jalali_updated_date",
        "reply_button",
    )

    fieldsets = (
        (
            "اطلاعات سؤال",
            {
                "fields": (
                    "product",
                    "user",
                    "status",
                    "replies_count",
                )
            },
        ),
        (
            "واکنش‌ها",
            {
                "fields": (
                    "like_count",
                    "dislike_count",
                )
            },
        ),
        (
            "متن سؤال",
            {
                "fields": (
                    "content",
                )
            },
        ),
        (
            "پاسخ",
            {
                "fields": (
                    "reply_button",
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
    # Replies Count
    # =====================================================

    @admin.display(
        description="تعداد پاسخ",
    )
    def replies_count(
        self,
        obj,
    ):

        return obj.replies.count()

    # =====================================================
    # Reply Button
    # =====================================================

    @admin.display(
        description="ایجاد پاسخ",
    )
    def reply_button(
        self,
        obj,
    ):

        if not obj or not obj.pk:

            return "-"

        url = (
            reverse(
                "admin:products_productquestionreply_add",
            )
            + f"?question={obj.pk}"
        )

        return format_html(
            '<a class="button" href="{}">'
            "اضافه کردن پاسخ"
            "</a>",
            url,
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
            ProductQuestionReply._meta.verbose_name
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
                    "products.view_productquestion",
                )
            )
        )

    def has_module_permission(
        self,
        request,
    ):

        return False


# =========================================================
# Product Question Reply
# =========================================================

@admin.register(
    ProductQuestionReply,
)
class ProductQuestionReplyAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "PRODUCT_QUESTION_REPLY"

    list_display = (
        "id",
        "question",
        "sender",
        "created_at",
    )

    search_fields = (
        "content",
        "question__content",
        "question__product__title",
        "sender__email",
    )

    list_filter = (
        "question__product",
        "created_at",
    )

    ordering = (
        "-created_at",
    )

    fieldsets = (
        (
            "اطلاعات",
            {
                "fields": (
                    "question",
                    "sender",
                )
            },
        ),
        (
            "متن پاسخ",
            {
                "fields": (
                    "content",
                )
            },
        ),
        (
            "تاریخ",
            {
                "fields": (
                    "created_at",
                )
            },
        ),
        (
            "لینک ها",
            {
                "fields": (
                    "back_to_question",
                )
            },
        ),
    )

    readonly_fields = (
        "sender",
        "created_at",
        "back_to_question",
    )

    # =====================================================
    # Question Link
    # =====================================================

    @admin.display(
        description="لینک سؤال",
    )
    def back_to_question(
        self,
        obj,
    ):

        if not obj:

            return "-"

        url = reverse(
            "admin:products_productquestion_change",
            args=[
                obj.question.pk,
            ],
        )

        return format_html(
            '<a class="button" href="{}">'
            "→ رفتن به سؤال"
            "</a>",
            url,
        )

    # =====================================================
    # Add Form
    # =====================================================

    def get_fieldsets(
        self,
        request,
        obj=None,
    ):

        if obj is None:

            return (
                (
                    "اطلاعات",
                    {
                        "fields": (
                            "question",
                        )
                    },
                ),
                (
                    "متن پاسخ",
                    {
                        "fields": (
                            "content",
                        )
                    },
                ),
            )

        return super().get_fieldsets(
            request,
            obj,
        )

    # =====================================================
    # Initial Question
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

        question = request.GET.get(
            "question",
        )

        if question:

            initial["question"] = question

        return initial

    # =====================================================
    # Save
    # =====================================================

    def save_model(
        self,
        request,
        obj,
        form,
        change,
    ):

        if not change:

            obj.sender = request.user

        super().save_model(
            request,
            obj,
            form,
            change,
        )

        if not change:

            obj.question.answer()

    # =====================================================
    # Redirect
    # =====================================================

    def response_add(
        self,
        request,
        obj,
        post_url_continue=None,
    ):

        return redirect(
            reverse(
                "admin:products_productquestion_change",
                args=[
                    obj.question.pk,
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
                    "products.add_productquestionreply",
                )
            )
        )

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
                    "products.view_productquestionreply",
                )
            )
        )

    def has_module_permission(
        self,
        request,
    ):

        return False
