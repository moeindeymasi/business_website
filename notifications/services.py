from .providers import (
    # KavenegarProvider,
    RayganSMSProvider,
)
from django.conf import (
    settings,
)
import re


# =========================================================
# SMS Service
# =========================================================

class SmsService:

    phone_regex = re.compile(
        r"^09\d{9}$"
    )

    # =====================================================
    # Phone Validation
    # =====================================================

    @classmethod
    def is_valid_phone(
        cls,
        phone,
    ):

        return bool(
            cls.phone_regex.fullmatch(
                phone,
            )
        )

    # =====================================================
    # Provider
    # =====================================================

    @staticmethod
    def get_provider():

        # if (
        #     settings.SMS_PROVIDER
        #     == "kavenegar"
        # ):

        #     return KavenegarProvider()

        if (
            settings.SMS_PROVIDER
            == "raygan"
        ):

            return RayganSMSProvider()

        raise ValueError(
            "Unknown SMS Provider"
        )

    # =====================================================
    # Send
    # =====================================================

    @classmethod
    def send(
        cls,
        phone,
        message,
    ):

        provider = cls.get_provider()

        return provider.send(
            phone,
            message,
        )
