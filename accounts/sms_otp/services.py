from django.conf import (
    settings,
)

from .providers.raygan import (
    RayganOtpSMSProvider,
)


# =========================================================
# Send OTP SMS
# =========================================================

def send_otp_sms(
    phone,
    code,
):

    if settings.SMS_PROVIDER == "raygan":

        provider = (
            RayganOtpSMSProvider()
        )

        return provider.send_otp(
            phone=phone,
            code=code,
        )

    raise ValueError(
        "OTP SMS provider is not configured."
    )
