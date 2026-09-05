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
# Checkout Exceptions
# =========================================================


class EmptyCartException(
    BadRequestAPIException,
):

    default_detail = (
        "سبد خرید خالی است."
    )

    default_code = (
        "empty_cart"
    )


class InventoryException(
    BadRequestAPIException,
):

    default_detail = (
        "موجودی کافی نیست."
    )

    default_code = (
        "insufficient_inventory"
    )


# =========================================================
# Shipping Exceptions
# =========================================================


class InvalidShippingMethodException(
    BadRequestAPIException,
):

    default_detail = (
        "روش ارسال معتبر نیست."
    )

    default_code = (
        "invalid_shipping_method"
    )


class InvalidShippingAddressException(
    BadRequestAPIException,
):

    default_detail = (
        "آدرس ارسال معتبر نیست."
    )

    default_code = (
        "invalid_shipping_address"
    )


# =========================================================
# PreInvoice Exceptions
# =========================================================


class PreInvoiceNotFoundException(
    NotFoundAPIException,
):

    default_detail = (
        "پیش‌فاکتور مورد نظر پیدا نشد."
    )

    default_code = (
        "preinvoice_not_found"
    )


class InvalidPreInvoiceStatusException(
    BadRequestAPIException,
):

    default_detail = (
        "وضعیت پیش‌فاکتور برای این عملیات معتبر نیست."
    )

    default_code = (
        "invalid_preinvoice_status"
    )


class InvalidPreInvoiceStateException(
    BadRequestAPIException,
):

    default_detail = (
        "وضعیت پیش‌فاکتور برای این عملیات معتبر نیست."
    )

    default_code = (
        "invalid_preinvoice_state"
    )


# =========================================================
# Order Exceptions
# =========================================================


class OrderNotFoundException(
    NotFoundAPIException,
):

    default_detail = (
        "سفارش مورد نظر پیدا نشد."
    )

    default_code = (
        "order_not_found"
    )


class InvalidOrderStatusException(
    BadRequestAPIException,
):

    default_detail = (
        "وضعیت سفارش برای این عملیات معتبر نیست."
    )

    default_code = (
        "invalid_order_status"
    )


class InvalidOrderStateException(
    BadRequestAPIException,
):

    default_detail = (

        "وضعیت سفارش برای این عملیات معتبر نیست."

    )

    default_code = (

        "invalid_order_state"

    )


class OrderValidationException(
    BadRequestAPIException,
):

    default_detail = (
        "اطلاعات سفارش برای انجام این عملیات معتبر نیست."
    )

    default_code = (
        "order_validation_error"
    )


# =========================================================
# Availability Request Exceptions
# =========================================================


class AvailabilityRequestNotFoundException(
    NotFoundAPIException,
):

    default_detail = (
        "درخواست موجودی مورد نظر پیدا نشد."
    )

    default_code = (
        "availability_request_not_found"
    )


class InvalidAvailabilityRequestStatusException(
    BadRequestAPIException,
):

    default_detail = (
        "وضعیت درخواست موجودی برای این عملیات معتبر نیست."
    )

    default_code = (
        "invalid_availability_request_status"
    )

# =========================================================
# Reservation Exceptions
# =========================================================


class ReservationException(
    BadRequestAPIException,
):

    default_detail = (
        "رزرو موجودی امکان پذیر نیست."
    )

    default_code = (
        "reservation_error"
    )


class ReservationNotFoundException(
    NotFoundAPIException,
):

    default_detail = (
        "رزرو مورد نظر پیدا نشد."
    )

    default_code = (
        "reservation_not_found"
    )


class InvalidReservationStatusException(
    BadRequestAPIException,
):

    default_detail = (
        "وضعیت رزرو برای این عملیات معتبر نیست."
    )

    default_code = (
        "invalid_reservation_status"
    )


# =========================================================
# Gateway Exceptions
# =========================================================


class GatewayRequestException(
    BadGatewayAPIException,
):

    default_detail = (
        "درخواست به درگاه پرداخت ارسال نشد."
    )

    default_code = (
        "gateway_request_failed"
    )


class GatewayVerificationException(
    BadGatewayAPIException,
):

    default_detail = (
        "تأیید تراکنش توسط درگاه انجام نشد."
    )

    default_code = (
        "gateway_verification_failed"
    )


# =========================================================
# Snapshot Exceptions
# =========================================================

class IncompleteAddressException(
    BadRequestAPIException,
):

    default_code = (
        "incomplete_address"
    )

    default_detail = {
        "اطلاعات آدرس کامل نیست."
    }
