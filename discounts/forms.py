from django import (
    forms,
)

from .models import (
    AutomaticDiscount,
    PersonalDiscountCode,
    PurchaseAmountDiscountSettings,
    ReferralDiscountSettings,
)

from common.admin.forms import (
    ThousandsSeparatorNumberInputForm,
)

# =========================================================
# Automatic Discount Apply Form
# =========================================================


class AutomaticDiscountApplyForm(
    forms.ModelForm,
):

    class Meta:

        model = AutomaticDiscount

        fields = [
            "title",
            "discount_percent",
            "max_discount_amount",
            "start",
            "end",
            "is_active",
        ]

        widgets = {

            "start": forms.DateTimeInput(
                attrs={
                    "type": "datetime-local",
                },
            ),

            "end": forms.DateTimeInput(
                attrs={
                    "type": "datetime-local",
                },
            ),

            "discount_percent": forms.NumberInput(
                attrs={
                    "step": "0.01",
                    "min": "0",
                    "max": "100",
                },
            ),

            # "max_discount_amount": forms.NumberInput(
            #     attrs={
            #         "step": "1",
            #         "min": "0",
            #     },
            # ),

            "max_discount_amount": ThousandsSeparatorNumberInputForm(),
        }

    # =====================================================
    # Labels
    # =====================================================

    def __init__(
        self,
        *args,
        products=None,
        **kwargs,
    ):

        super().__init__(
            *args,
            **kwargs,
        )

        self.products = products

        self.fields[
            "title"
        ].label = "عنوان تخفیف"

        self.fields[
            "discount_percent"
        ].label = "درصد تخفیف"

        self.fields[
            "max_discount_amount"
        ].label = "حداکثر مبلغ تخفیف"

        self.fields[
            "start"
        ].label = "تاریخ شروع"

        self.fields[
            "end"
        ].label = "تاریخ پایان"

        self.fields[
            "is_active"
        ].label = "فعال"

        self.fields[
            "discount_percent"
        ].help_text = (
            "درصد تخفیف بین ۰ تا ۱۰۰"
        )

        self.fields[
            "max_discount_amount"
        ].help_text = (
            "در صورت تعیین، مبلغ تخفیف "
            "از این مقدار بیشتر نمی‌شود."
        )


class AutomaticDiscountForm(
    forms.ModelForm,
):

    class Meta:

        model = AutomaticDiscount

        fields = [
            "discount_percent",
            "max_discount_amount",
        ]

        widgets = {

            "discount_percent": forms.NumberInput(
                attrs={
                    "step": "0.01",
                    "min": "0",
                    "max": "100",
                },
            ),

            "max_discount_amount": ThousandsSeparatorNumberInputForm(),
        }


class PersonalDiscountForm(
    forms.ModelForm,
):

    class Meta:

        model = PersonalDiscountCode

        fields = [
            "discount_percent",
            "max_discount_amount",
        ]

        widgets = {

            "discount_percent": forms.NumberInput(
                attrs={
                    "step": "0.01",
                    "min": "0",
                    "max": "100",
                },
            ),

            "max_discount_amount": ThousandsSeparatorNumberInputForm(),
        }


class PurchaseAmountDiscountSettingsForm(
    forms.ModelForm,
):

    class Meta:

        model = PurchaseAmountDiscountSettings

        fields = [
            "discount_percent",
            "max_discount_amount",
            "min_purchase_amount",
        ]

        widgets = {

            "discount_percent": forms.NumberInput(
                attrs={
                    "step": "0.01",
                    "min": "0",
                    "max": "100",
                },
            ),

            "max_discount_amount": ThousandsSeparatorNumberInputForm(),

            "min_purchase_amount": ThousandsSeparatorNumberInputForm(),
        }


class ReferralDiscountSettingsForm(
    forms.ModelForm,
):

    class Meta:

        model = ReferralDiscountSettings

        fields = [
            "discount_percent",
            "max_discount_amount",
        ]

        widgets = {

            "discount_percent": forms.NumberInput(
                attrs={
                    "step": "0.01",
                    "min": "0",
                    "max": "100",
                },
            ),

            "max_discount_amount": ThousandsSeparatorNumberInputForm(),
        }
