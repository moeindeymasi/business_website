import re

from django.conf import (
    settings,
)

from common.utils.logger import (
    log_admin,
)

from .providers.raygan import (
    RayganSMSProvider,
)


# =========================================================
# Phone Mask
# =========================================================

def mask_phone(
    phone,
):

    phone = str(
        phone
    )

    if len(
        phone
    ) < 7:

        return phone

    return (
        f"{phone[:4]}"
        f"*****"
        f"{phone[-2:]}"
    )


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

        phone = str(
            phone
        ).strip()

        is_valid = bool(
            cls.phone_regex.fullmatch(
                phone
            )
        )

        if not is_valid:

            log_admin(
                event=(
                    "ADMIN_REQUEST_SMS_"
                    "INVALID_PHONE"
                ),
                level="warning",
                phone=mask_phone(
                    phone
                ),
            )

        return is_valid

    # =====================================================
    # Provider
    # =====================================================

    @staticmethod
    def get_provider():

        provider_name = (
            settings.SMS_PROVIDER
        )

        # =================================================
        # Raygan
        # =================================================

        if provider_name == "raygan":

            log_admin(
                event=(
                    "ADMIN_REQUEST_SMS_"
                    "PROVIDER_SELECTED"
                ),
                provider=provider_name,
            )

            return (
                RayganSMSProvider()
            )

        # =================================================
        # Unknown Provider
        # =================================================

        log_admin(
            event=(
                "ADMIN_REQUEST_SMS_"
                "PROVIDER_NOT_CONFIGURED"
            ),
            level="error",
            provider=provider_name,
        )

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
        pattern_id,
        tokens,
    ):

        phone = str(
            phone
        ).strip()

        masked_phone = (
            mask_phone(
                phone
            )
        )

        # =================================================
        # Send Started
        # =================================================

        log_admin(
            event=(
                "ADMIN_REQUEST_SMS_"
                "SEND_STARTED"
            ),
            phone=masked_phone,
            pattern_id=pattern_id,
        )

        try:

            # =============================================
            # Provider
            # =============================================

            provider = (
                cls.get_provider()
            )

            # =============================================
            # Send SMS
            # =============================================

            result = provider.send_pattern(
                phone,
                pattern_id,
                tokens,
            )

        except Exception as exc:

            log_admin(
                event=(
                    "ADMIN_REQUEST_SMS_"
                    "SEND_EXCEPTION"
                ),
                level="error",
                exception=exc,
                phone=masked_phone,
                pattern_id=pattern_id,
            )

            raise

        # =================================================
        # Send Failed
        # =================================================

        if not result.get(
            "success"
        ):

            log_admin(
                event=(
                    "ADMIN_REQUEST_SMS_"
                    "SEND_FAILED"
                ),
                level="warning",
                phone=masked_phone,
                pattern_id=pattern_id,
                error=result.get(
                    "error"
                ),
            )

            return result

        # =================================================
        # Send Success
        # =================================================

        log_admin(
            event=(
                "ADMIN_REQUEST_SMS_"
                "SEND_SUCCESS"
            ),
            phone=masked_phone,
            pattern_id=pattern_id,
            provider_message_id=(
                result.get(
                    "provider_message_id"
                )
            ),
        )

        return result
