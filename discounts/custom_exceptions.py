from rest_framework.exceptions import (
    APIException,
)

from rest_framework import (
    status,
)


class BadRequestAPIException(APIException):
    status_code = status.HTTP_400_BAD_REQUEST

# =========================================================
# Discount Exceptions
# =========================================================


class InvalidDiscountCodeException(
    BadRequestAPIException,
):

    default_detail = (
        "کد تخفیف وارد شده معتبر نیست."
    )

    default_code = (
        "invalid_discount_code"
    )


class DiscountNotStartedException(
    BadRequestAPIException,
):

    default_detail = (
        "زمان استفاده از این کد تخفیف هنوز فرانرسیده است."
    )

    default_code = (
        "discount_not_started"
    )


class DiscountExpiredException(
    BadRequestAPIException,
):

    default_detail = (
        "مهلت استفاده از این کد تخفیف به پایان رسیده است."
    )

    default_code = (
        "discount_expired"
    )


class DiscountUsageLimitException(
    BadRequestAPIException,
):

    default_detail = (
        "سقف مجاز استفاده از این کد تخفیف به پایان رسیده است."
    )

    default_code = (
        "discount_usage_limit_reached"
    )
