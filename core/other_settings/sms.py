from decouple import config

# ===================================
# SMS Settings
# ===================================

SMS_PROVIDER = config(
    "SMS_PROVIDER",
    default="raygan"
)

SHOW_SMS_PROVIDER_ERRORS = config(
    "SHOW_SMS_PROVIDER_ERRORS",
    cast=bool,
    default=False,
)
# raygan sms

RAYGAN_SMS_USERNAME = config("RAYGAN_SMS_USERNAME")
RAYGAN_SMS_PASSWORD = config("RAYGAN_SMS_PASSWORD")
RAYGAN_SMS_SENDER = config("RAYGAN_SMS_SENDER")

# kavenegar
KAVENEGAR_API_KEY = config(
    "KAVENEGAR_API_KEY",
    default=""
)

KAVENEGAR_SENDER = config(
    "KAVENEGAR_SENDER",
    default=""
)
