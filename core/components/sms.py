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

# for otp code sms
RAYGAN_ACCESS_HASH = config("RAYGAN_ACCESS_HASH")
RAYGAN_OTP_PATTERN_ID = config("RAYGAN_OTP_PATTERN_ID")

# for availability sms
RAYGAN_AVAILABILITY_APPROVED_PATTERN_ID = config(
    "RAYGAN_AVAILABILITY_APPROVED_PATTERN_ID")

RAYGAN_AVAILABILITY_REJECTED_PATTERN_ID = config(
    "RAYGAN_AVAILABILITY_REJECTED_PATTERN_ID")

# kavenegar
KAVENEGAR_API_KEY = config(
    "KAVENEGAR_API_KEY",
    default=""
)

KAVENEGAR_SENDER = config(
    "KAVENEGAR_SENDER",
    default=""
)
