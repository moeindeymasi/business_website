from decimal import (
    Decimal,
)

from django.utils import (
    timezone,
)

from discounts.models.personal import (
    PersonalDiscountCode,
)

from .. import (
    custom_exceptions,
)

from common.utils.logger import (
    log_discount,
)

# =========================================================
# Checkout Discount Service
# =========================================================


class CheckoutDiscountService:

    # =====================================================
    # Apply Discount
    # =====================================================

    @classmethod
    def apply(
        cls,
        subtotal,
        code,
        user,
        is_recheck=False,
    ):

        # ---------------------------------------------
        # No Discount Code
        # ---------------------------------------------

        if not code:

            return {
                "discount": None,

                "personal_discount_amount": (
                    Decimal("0")
                ),

                "total": subtotal,
            }

        # ---------------------------------------------
        # Resolve Discount
        # ---------------------------------------------

        discount = (
            cls.resolve_discount(
                code=code,
            )
        )

        # ---------------------------------------------
        # Validate
        # ---------------------------------------------

        cls.validate_discount(
            discount=discount,
            user=user,
            is_recheck=is_recheck
        )

        # ---------------------------------------------
        # Calculate
        # ---------------------------------------------

        personal_discount_amount = (
            cls.calculate_discount_amount(
                discount=discount,
                subtotal=subtotal,
            )
        )

        total = (
            subtotal
            -
            personal_discount_amount
        )

        return {

            "discount": discount,

            "personal_discount_amount": (
                personal_discount_amount
            ),

            "total": (
                total
            ),
        }

    # =====================================================
    # Resolve Discount
    # =====================================================

    @staticmethod
    def resolve_discount(
        code,
    ):

        discount = (
            PersonalDiscountCode.objects
            .filter(
                code=code,
            )
            .first()
        )

        if not discount:

            raise (
                custom_exceptions
                .InvalidDiscountCodeException()
            )

        return discount

    # =====================================================
    # Validate Discount
    # =====================================================

    @staticmethod
    def validate_discount(
        discount,
        user,
        is_recheck=False,
    ):

        now = timezone.now()

        if not is_recheck and discount.is_used:

            raise (
                custom_exceptions
                .DiscountUsageLimitException()
            )

        if (
            discount.start
            and
            discount.start > now
        ):

            raise (
                custom_exceptions
                .DiscountNotStartedException()
            )

        if (
            discount.end
            and
            discount.end < now
        ):

            raise (
                custom_exceptions
                .DiscountExpiredException()
            )

    # =====================================================
    # Calculate Discount Amount
    # =====================================================

    @staticmethod
    def calculate_discount_amount(
        discount,
        subtotal,
    ):

        # ---------------------------------------------
        # Percentage
        # ---------------------------------------------

        amount = (
            subtotal
            *
            discount.discount_percent
            /
            Decimal("100")
        )

        # ---------------------------------------------
        # Max Discount Cap
        # ---------------------------------------------

        if (
            discount.max_discount_amount
            and
            amount > discount.max_discount_amount
        ):

            amount = (
                discount.max_discount_amount
            )

        # ---------------------------------------------
        # Prevent Negative Balance
        # ---------------------------------------------

        if amount > subtotal:

            amount = subtotal

        return amount

    # =====================================================
    # Use Discount Code
    # =====================================================

    @classmethod
    def use_discount_code(
        cls,
        code,
    ):

        discount = (
            cls.resolve_discount(
                code=code,
            )
        )

        old_is_used = discount.is_used

        discount.is_used = True

        discount.save(
            update_fields=[
                "is_used"
            ]
        )

        log_discount(
            event="PERSONAL_DISCOUNT_CODE_USED",
            object_id=discount.pk,
            object_repr=str(discount),
            changes={
                "is_used": {
                    "old": str(old_is_used),
                    "new": str(discount.is_used),
                }
            },
        )

    # =====================================================
    # Free Discount Code
    # =====================================================

    @classmethod
    def free_discount_code(
        cls,
        code,
    ):

        discount = (
            cls.resolve_discount(
                code=code,
            )
        )

        old_is_used = discount.is_used

        discount.is_used = False

        discount.save(
            update_fields=[
                "is_used"
            ]
        )

        log_discount(
            event="PERSONAL_DISCOUNT_CODE_FREED",
            object_id=discount.pk,
            object_repr=str(discount),
            changes={
                "is_used": {
                    "old": str(old_is_used),
                    "new": str(discount.is_used),
                }
            },
        )
