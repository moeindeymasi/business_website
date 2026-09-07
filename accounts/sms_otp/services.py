from django.conf import (
    settings,
)

from common.utils.logger import (
    log_auth,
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

    provider_name = (
        settings.SMS_PROVIDER
    )

    log_auth(
        event="PHONE_OTP_PROVIDER_SELECTED",
        provider=provider_name,
    )

    if provider_name == "raygan":

        provider = (
            RayganOtpSMSProvider()
        )

        return provider.send_otp(
            phone=phone,
            code=code,
        )

    log_auth(
        event="PHONE_OTP_PROVIDER_NOT_CONFIGURED",
        level="error",
        provider=provider_name,
    )

    raise ValueError(
        "OTP SMS provider is not configured."
    )
