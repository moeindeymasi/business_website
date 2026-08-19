from datetime import (
    timedelta,
)

from decimal import (
    Decimal,
)

from secrets import (
    token_urlsafe,
)

from django.utils import (
    timezone,
)

from discounts.models.personal import (
    PersonalDiscountCode,
)

from discounts.models.discount_settings import (
    ReferralDiscountSettings,
    PurchaseAmountDiscountSettings,
)

from common.utils.logger import (
    log_discount,
)


class PersonalDiscountService:

    # =====================================================
    # Generate Code
    # =====================================================

    @staticmethod
    def generate_code():

        while True:

            code = (
                token_urlsafe(8)
                .upper()
                .replace(
                    "-",
                    "",
                )
                .replace(
                    "_",
                    "",
                )
            )

            code = code[:10]

            if not PersonalDiscountCode.objects.filter(
                code=code
            ).exists():

                return code

    # =====================================================
    # Create For Referrer
    # =====================================================

    @classmethod
    def create_for_referrer(
        cls,
        user,
    ):

        discount_setting = (
            ReferralDiscountSettings.objects.first()
        )

        if not discount_setting:

            return None

        now = timezone.now()

        discount = (
            PersonalDiscountCode.objects.create(
                user=user,
                code=cls.generate_code(),
                discount_percent=(
                    discount_setting.discount_percent
                ),
                max_discount_amount=(
                    discount_setting.max_discount_amount
                ),
                start=now,
                end=now + timedelta(
                    days=discount_setting.validity_days
                ),
            )
        )

        log_discount(
            event="REFERRAL_PERSONAL_DISCOUNT_CREATED",
            object_id=discount.pk,
            object_repr=str(discount),
            changes={
                "user": user.username,
            },
        )

        return discount

    # =====================================================
    # Create For High Purchase
    # =====================================================

    @classmethod
    def create_for_high_purchase(
        cls,
        user,
        order_total_amount,
    ):

        order_total_amount = Decimal(
            order_total_amount
        )

        matching_discount_setting = (
            PurchaseAmountDiscountSettings.objects.filter(
                min_purchase_amount__lte=order_total_amount,
            )
            .order_by(
                "-min_purchase_amount",
            )
            .first()
        )

        if not matching_discount_setting:

            return None

        now = timezone.now()

        discount = (
            PersonalDiscountCode.objects.create(
                user=user,
                code=cls.generate_code(),
                discount_percent=(
                    matching_discount_setting.discount_percent
                ),
                max_discount_amount=(
                    matching_discount_setting.max_discount_amount
                ),
                start=now,
                end=now + timedelta(
                    days=matching_discount_setting.validity_days
                ),
            )
        )

        log_discount(
            event="PURCHASE_AMOUNT_PERSONAL_DISCOUNT_CREATED",
            object_id=discount.pk,
            object_repr=str(discount),
            changes={
                "user": user.username,
            },
        )

        return discount

    # =====================================================
    # Validate Code
    # =====================================================

    @staticmethod
    def validate_code(
        code,
        user,
    ):

        now = timezone.now()

        discount = (
            PersonalDiscountCode.objects
            .filter(
                code=code,
                user=user,
                is_used=False,
                start__lte=now,
                end__gt=now,
            )
            .first()
        )

        if not discount:

            return None

        return discount

    # =====================================================
    # Calculate
    # =====================================================

    @staticmethod
    def calculate_discount(
        price,
        discount,
    ):

        price = Decimal(
            price
        )

        discount_amount = (
            price
            * discount.discount_percent
            / Decimal("100")
        )

        if (
            discount.max_discount_amount
            is not None
        ):

            discount_amount = min(
                discount_amount,
                discount.max_discount_amount,
            )

        return max(
            price - discount_amount,
            Decimal("0"),
        )
