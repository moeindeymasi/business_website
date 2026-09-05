from decouple import config

ORDERS_RESERVATION_EXPIRATION_MINUTES = config(
    "ORDERS_RESERVATION_EXPIRATION_MINUTES",
    cast=int,
    default=15,
)

AVAILABILITY_REQUEST_RESERVATION_EXPIRATION_HOURS = config(
    "AVAILABILITY_REQUEST_RESERVATION_EXPIRATION_HOURS",
    cast=int,
    default=24,
)

PAYMENT_PROVIDER = config(
    "PAYMENT_PROVIDER",
    default="zarinpal",
)

ZARINPAL_MERCHANT_ID = config(
    "ZARINPAL_MERCHANT_ID",
    default="",
)

ZARINPAL_SANDBOX = config(
    "ZARINPAL_SANDBOX",
    cast=bool,
    default=True,
)

PAYMENT_CALLBACK_URL = config(
    "PAYMENT_CALLBACK_URL",
    default="",
)
