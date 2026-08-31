from django import (
    forms,
)

from django.core.exceptions import (
    ValidationError,
)

from django.forms.models import (
    BaseInlineFormSet,
)

from ..models.product_relations import (
    ProductVariant,
)

from ..models.options import (
    ProductOptionValue,
)

from common.admin.forms import (
    ThousandsSeparatorNumberInputForm,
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

        widgets = {
            "price": ThousandsSeparatorNumberInputForm(),
        }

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
