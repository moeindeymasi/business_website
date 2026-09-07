import random

import requests

from django.conf import (
    settings,
)

from requests.auth import (
    HTTPBasicAuth,
)

from common.utils.logger import (
    log_auth,
)

from .base import (
    BaseOtpSMSProvider,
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
# Raygan OTP SMS Provider
# =========================================================

class RayganOtpSMSProvider(
    BaseOtpSMSProvider,
):

    BASE_URL = (
        "https://smspanel.trez.ir/"
        "api/smsAPI/SendMessage"
    )

    # =====================================================
    # OTP
    # =====================================================

    def send_otp(
        self,
        phone,
        code,
    ):

        return self.send_pattern(
            phone=phone,
            pattern_id=(
                settings
                .RAYGAN_OTP_PATTERN_ID
            ),
            tokens=[
                code,
            ],
        )

    # =====================================================
    # Pattern
    # =====================================================

    def send_pattern(
        self,
        phone,
        pattern_id,
        tokens,
    ):

        access_hash = (
            settings
            .RAYGAN_ACCESS_HASH
        )

        masked_phone = (
            mask_phone(
                phone
            )
        )

        normalized_tokens = [
            (
                str(
                    token
                ).strip()
                if str(
                    token
                ).strip()
                else "-"
            )
            for token in tokens
        ]

        message = (
            "@".join(
                [
                    "",
                    access_hash,
                    pattern_id,
                    *normalized_tokens,
                ]
            )
        )

        payload = {
            "PhoneNumber": (
                settings
                .RAYGAN_SMS_SENDER
            ),
            "Message": message,
            "Mobiles": [
                phone,
            ],
            "UserGroupID": str(
                random.randint(
                    10000000,
                    99999999,
                )
            ),
            "SendDateInTimeStamp": 0,
        }

        log_auth(
            event="RAYGAN_OTP_REQUEST_STARTED",
            phone=masked_phone,
            pattern_id=pattern_id,
        )

        try:

            response = (
                requests.post(
                    self.BASE_URL,
                    json=payload,
                    auth=HTTPBasicAuth(
                        settings
                        .RAYGAN_SMS_USERNAME,
                        settings
                        .RAYGAN_SMS_PASSWORD,
                    ),
                    timeout=15,
                )
            )

            response.raise_for_status()

            data = (
                response.json()
            )

            # =============================================
            # Provider Success
            # =============================================

            if data.get(
                "Code"
            ) == 0:

                provider_message_id = (
                    str(
                        data.get(
                            "Result",
                            "",
                        )
                    )
                )

                log_auth(
                    event="RAYGAN_OTP_SENT",
                    phone=masked_phone,
                    pattern_id=pattern_id,
                    provider_message_id=(
                        provider_message_id
                    ),
                )

                return {
                    "success": True,
                    "provider_message_id": (
                        provider_message_id
                    ),
                    "error": "",
                }

            # =============================================
            # Provider Rejected
            # =============================================

            error_message = (
                data.get(
                    "Message",
                    "خطای نامشخص",
                )
            )

            log_auth(
                event="RAYGAN_OTP_REJECTED",
                level="warning",
                phone=masked_phone,
                pattern_id=pattern_id,
                provider_code=(
                    data.get(
                        "Code"
                    )
                ),
                provider_error=(
                    error_message
                ),
            )

            return {
                "success": False,
                "provider_message_id": "",
                "error": (
                    f"API Error "
                    f"({data.get('Code')}): "
                    f"{error_message}"
                ),
            }

        # =================================================
        # Timeout
        # =================================================

        except requests.exceptions.Timeout as exc:

            log_auth(
                event="RAYGAN_OTP_TIMEOUT",
                level="error",
                exception=exc,
                phone=masked_phone,
                pattern_id=pattern_id,
            )

            return self._error_response(
                exc,
                (
                    "Timeout Error: "
                    "زمان پاسخگویی سرور ریگان "
                    "به پایان رسید."
                ),
            )

        # =================================================
        # Connection Error
        # =================================================

        except requests.exceptions.ConnectionError as exc:

            log_auth(
                event="RAYGAN_OTP_CONNECTION_ERROR",
                level="error",
                exception=exc,
                phone=masked_phone,
                pattern_id=pattern_id,
            )

            return self._error_response(
                exc,
                (
                    "Connection Error: "
                    "ارتباط با سرور ریگان "
                    "برقرار نشد."
                ),
            )

        # =================================================
        # HTTP Error
        # =================================================

        except requests.exceptions.HTTPError as exc:

            log_auth(
                event="RAYGAN_OTP_HTTP_ERROR",
                level="error",
                exception=exc,
                phone=masked_phone,
                pattern_id=pattern_id,
            )

            return self._error_response(
                exc,
                f"HTTP Error: {exc}",
            )

        # =================================================
        # Request Error
        # =================================================

        except requests.exceptions.RequestException as exc:

            log_auth(
                event="RAYGAN_OTP_REQUEST_ERROR",
                level="error",
                exception=exc,
                phone=masked_phone,
                pattern_id=pattern_id,
            )

            return self._error_response(
                exc,
                (
                    "Request Error: "
                    "خطا در ارسال درخواست به ریگان."
                ),
            )

        # =================================================
        # Invalid JSON
        # =================================================

        except ValueError as exc:

            log_auth(
                event="RAYGAN_OTP_INVALID_RESPONSE",
                level="error",
                exception=exc,
                phone=masked_phone,
                pattern_id=pattern_id,
            )

            return self._error_response(
                exc,
                (
                    "پاسخ نامعتبر از وب‌سرویس "
                    "ریگان دریافت شد."
                ),
            )

        # =================================================
        # Unknown Error
        # =================================================

        except Exception as exc:

            log_auth(
                event="RAYGAN_OTP_UNKNOWN_ERROR",
                level="error",
                exception=exc,
                phone=masked_phone,
                pattern_id=pattern_id,
            )

            return self._error_response(
                exc,
                "خطای نامشخص در سرویس ریگان.",
            )
