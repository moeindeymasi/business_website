from rest_framework import (
    status,
)

from rest_framework.exceptions import (
    APIException,
)


class BadRequestAPIException(
    APIException,
):

    status_code = status.HTTP_400_BAD_REQUEST


class NotFoundAPIException(
    APIException,
):

    status_code = status.HTTP_404_NOT_FOUND


class BadGatewayAPIException(
    APIException,
):

    status_code = status.HTTP_502_BAD_GATEWAY


class ServiceUnavailableAPIException(
    APIException,
):

    status_code = status.HTTP_503_SERVICE_UNAVAILABLE

# =========================================================
# Payment Exceptions
# =========================================================


class PaymentAttemptNotFoundException(
    NotFoundAPIException,
):

    default_detail = (
        "تلاش پرداخت مورد نظر پیدا نشد."
    )

    default_code = (
        "payment_attempt_not_found"
    )


class InvalidPaymentAttemptStatusException(
    BadRequestAPIException,
):

    default_detail = (
        "وضعیت تلاش پرداخت برای این عملیات معتبر نیست."
    )

    default_code = (
        "invalid_payment_attempt_status"
    )


class InvalidPaymentAttemptStateException(
    BadRequestAPIException,
):

    default_detail = (
        "وضعیت تلاش پرداخت برای این عملیات معتبر نیست."
    )

    default_code = (
        "invalid_payment_attempt_state"
    )


class PaymentAttemptExpiredException(
    BadRequestAPIException,
):

    default_detail = (
        "زمان پرداخت به پایان رسیده است."
    )

    default_code = (
        "payment_attempt_expired"
    )

# --------------------------------------------------------------


class DuplicateCallbackException(
    BadRequestAPIException,
):

    default_detail = (
        "این callback قبلاً پردازش شده است."
    )

    default_code = (
        "duplicate_callback"
    )


class PaymentAttemptGatewayException(
    BadGatewayAPIException,
):

    default_detail = (
        "خطا در ارتباط با درگاه پرداخت."
    )

    default_code = (
        "payment_attempt_gateway_error"
    )


class InvalidPaymentAttemptGatewayException(
    ServiceUnavailableAPIException,
):

    default_detail = (
        "درگاه پرداخت پیکربندی نشده یا معتبر نیست."
    )

    default_code = (
        "invalid_payment_attempt_gateway"
    )


class PaymentAttemptVerificationException(
    BadRequestAPIException,
):

    default_detail = (
        "تأیید پرداخت انجام نشد."
    )

    default_code = (
        "payment_attempt_verification_failed"
    )
# --------------------------------------------------------------
