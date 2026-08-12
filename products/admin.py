from django import forms

from django.contrib import admin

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

from common.admin.mixins import (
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

        return request.user.is_superuser

    def has_delete_permission(
        self,
        request,
        obj=None,
    ):

        return request.user.is_superuser

    def has_change_permission(
        self,
        request,
        obj=None,
    ):

        return request.user.is_superuser

    def has_view_permission(
        self,
        request,
        obj=None,
    ):

        return request.user.is_superuser

    def has_module_permission(
        self,
        request,
    ):

        return request.user.is_superuser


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

        return request.user.is_superuser

    def has_delete_permission(
        self,
        request,
        obj=None,
    ):

        return request.user.is_superuser

    def has_change_permission(
        self,
        request,
        obj=None,
    ):

        return request.user.is_superuser

    def has_view_permission(
        self,
        request,
        obj=None,
    ):

        return request.user.is_superuser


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

    def clean_option_values(self):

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

    def clean(self):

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

    def clean(self):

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
            and obj is not None
        )

    def has_delete_permission(
        self,
        request,
        obj=None,
    ):

        return request.user.is_superuser

    def has_change_permission(
        self,
        request,
        obj=None,
    ):

        return request.user.is_superuser

    def has_view_permission(
        self,
        request,
        obj=None,
    ):

        return request.user.is_superuser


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
    # Permissions
    # =====================================================

    def has_add_permission(
        self,
        request,
    ):

        return request.user.is_superuser

    def has_delete_permission(
        self,
        request,
        obj=None,
    ):

        return request.user.is_superuser

    def has_change_permission(
        self,
        request,
        obj=None,
    ):

        return request.user.is_superuser

    def has_view_permission(
        self,
        request,
        obj=None,
    ):

        return request.user.is_superuser

    def has_module_permission(
        self,
        request,
    ):

        return request.user.is_superuser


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

        return request.user.is_superuser

    def has_change_permission(
        self,
        request,
        obj=None,
    ):

        return request.user.is_superuser

    def has_view_permission(
        self,
        request,
        obj=None,
    ):

        return request.user.is_superuser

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

        return request.user.is_superuser

    def has_delete_permission(
        self,
        request,
        obj=None,
    ):

        return request.user.is_superuser

    def has_change_permission(
        self,
        request,
        obj=None,
    ):

        return request.user.is_superuser

    def has_view_permission(
        self,
        request,
        obj=None,
    ):

        return request.user.is_superuser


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
    # Permissions
    # =====================================================

    def has_add_permission(
        self,
        request,
    ):

        return request.user.is_superuser

    def has_delete_permission(
        self,
        request,
        obj=None,
    ):

        return request.user.is_superuser

    def has_change_permission(
        self,
        request,
        obj=None,
    ):

        return request.user.is_superuser

    def has_view_permission(
        self,
        request,
        obj=None,
    ):

        return request.user.is_superuser

    def has_module_permission(
        self,
        request,
    ):

        return request.user.is_superuser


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

        return request.user.is_superuser

    def has_delete_permission(
        self,
        request,
        obj=None,
    ):

        return request.user.is_superuser

    def has_change_permission(
        self,
        request,
        obj=None,
    ):

        return request.user.is_superuser

    def has_view_permission(
        self,
        request,
        obj=None,
    ):

        return request.user.is_superuser

    def has_module_permission(
        self,
        request,
    ):

        return request.user.is_superuser

# =========================================================
# Product Review
# =========================================================


@admin.register(ProductReview)
class ProductReviewAdmin(
    admin.ModelAdmin,
):

    list_display = (
        "id",
        "product",
        "user",
        "rating",
        "is_approved",
        "created_at",
    )

    list_filter = (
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
        "created_at",
        "updated_at",
    )

    list_editable = (
        "is_approved",
    )


# =========================================================
# Product Question Reply Inline
# =========================================================

class ProductQuestionReplyInline(
    admin.TabularInline,
):

    model = ProductQuestionReply

    extra = 1

    fields = (
        "sender",
        "content",
        "created_at",
    )

    readonly_fields = (
        "sender",
        "created_at",
    )

    def has_add_permission(
        self,
        request,
        obj=None,
    ):

        return (
            request.user.is_staff
            or request.user.is_superuser
        )


# =========================================================
# Product Question
# =========================================================

@admin.register(
    ProductQuestion
)
class ProductQuestionAdmin(
    admin.ModelAdmin,
):

    list_display = (
        "id",
        "product",
        "user",
        "status",
        "created_at",
    )

    list_filter = (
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
        "created_at",
        "updated_at",
    )

    inlines = (
        ProductQuestionReplyInline,
    )
