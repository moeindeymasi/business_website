import traceback

from django.conf import (
    settings,
)


# =========================================================
# Base OTP SMS Provider
# =========================================================

class BaseOtpSMSProvider:

    def send_otp(
        self,
        phone,
        code,
    ):

        raise NotImplementedError

    def send_pattern(
        self,
        phone,
        pattern_id,
        tokens,
    ):

        raise NotImplementedError

    def _error_response(
        self,
        exception,
        default_message,
    ):

        if settings.SHOW_SMS_PROVIDER_ERRORS:

            traceback.print_exc()

            return {
                "success": False,
                "provider_message_id": "",
                "error": repr(exception),
            }

        return {
            "success": False,
            "provider_message_id": "",
            "error": default_message,
        }
