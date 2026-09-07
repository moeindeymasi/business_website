import random

import requests

from django.conf import (
    settings,
)

from requests.auth import (
    HTTPBasicAuth,
)

from common.utils.logger import (
    log_admin,
)

from .base import (
    BaseSMSProvider,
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
# Raygan SMS Provider
# =========================================================

class RayganSMSProvider(
    BaseSMSProvider,
):

    BASE_URL = (
        "https://smspanel.trez.ir/"
        "api/smsAPI/SendMessage"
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
        """
        ارسال پیامک Pattern از طریق Raygan.

        این Provider صرفاً برای ارسال پیامک‌های
        تأیید و رد درخواست‌های کاربر از پنل ادمین
        استفاده می‌شود.

        Message:

        @AccessHash@PatternId@Token1@Token2@...

        نکته:

        متن Message و Tokenها نباید در Log ثبت شوند.
        """

        # =================================================
        # Normalize
        # =================================================

        phone = str(
            phone
        ).strip()

        masked_phone = (
            mask_phone(
                phone
            )
        )

        # =================================================
        # Access Hash
        # =================================================

        access_hash = (
            settings.RAYGAN_ACCESS_HASH
        )

        # =================================================
        # Tokens
        # =================================================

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

        # =================================================
        # Message
        # =================================================

        message = "@".join(
            [
                "",
                access_hash,
                pattern_id,
                *normalized_tokens,
            ]
        )

        # =================================================
        # Payload
        # =================================================

        payload = {
            "PhoneNumber": (
                settings.RAYGAN_SMS_SENDER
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

        # =================================================
        # Request Started
        # =================================================

        log_admin(
            event=(
                "ADMIN_REQUEST_SMS_PROVIDER_"
                "REQUEST_STARTED"
            ),
            provider="raygan",
            phone=masked_phone,
            pattern_id=pattern_id,
        )

        try:

            # =============================================
            # Send Request
            # =============================================

            response = requests.post(
                self.BASE_URL,
                json=payload,
                auth=HTTPBasicAuth(
                    settings.RAYGAN_SMS_USERNAME,
                    settings.RAYGAN_SMS_PASSWORD,
                ),
                timeout=15,
            )

            # =============================================
            # HTTP Status
            # =============================================

            response.raise_for_status()

            # =============================================
            # Parse Response
            # =============================================

            data = response.json()

            # =============================================
            # Provider Success
            # =============================================

            if data.get(
                "Code"
            ) == 0:

                provider_message_id = str(
                    data.get(
                        "Result",
                        "",
                    )
                )

                log_admin(
                    event=(
                        "ADMIN_REQUEST_SMS_PROVIDER_"
                        "SENT"
                    ),
                    provider="raygan",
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

            provider_code = data.get(
                "Code"
            )

            provider_error = data.get(
                "Message",
                "خطای نامشخص",
            )

            log_admin(
                event=(
                    "ADMIN_REQUEST_SMS_PROVIDER_"
                    "REJECTED"
                ),
                level="warning",
                provider="raygan",
                phone=masked_phone,
                pattern_id=pattern_id,
                provider_code=provider_code,
                provider_error=provider_error,
            )

            return {
                "success": False,
                "provider_message_id": "",
                "error": (
                    f"API Error "
                    f"({provider_code}): "
                    f"{provider_error}"
                ),
            }

        # =================================================
        # Timeout
        # =================================================

        except requests.exceptions.Timeout as exc:

            log_admin(
                event=(
                    "ADMIN_REQUEST_SMS_PROVIDER_"
                    "TIMEOUT"
                ),
                level="error",
                exception=exc,
                provider="raygan",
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

            log_admin(
                event=(
                    "ADMIN_REQUEST_SMS_PROVIDER_"
                    "CONNECTION_ERROR"
                ),
                level="error",
                exception=exc,
                provider="raygan",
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

            log_admin(
                event=(
                    "ADMIN_REQUEST_SMS_PROVIDER_"
                    "HTTP_ERROR"
                ),
                level="error",
                exception=exc,
                provider="raygan",
                phone=masked_phone,
                pattern_id=pattern_id,
                status_code=(
                    getattr(
                        response,
                        "status_code",
                        None,
                    )
                ),
            )

            return self._error_response(
                exc,
                f"HTTP Error: {exc}",
            )

        # =================================================
        # Request Error
        # =================================================

        except requests.exceptions.RequestException as exc:

            log_admin(
                event=(
                    "ADMIN_REQUEST_SMS_PROVIDER_"
                    "REQUEST_ERROR"
                ),
                level="error",
                exception=exc,
                provider="raygan",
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
        # Invalid Response
        # =================================================

        except ValueError as exc:

            log_admin(
                event=(
                    "ADMIN_REQUEST_SMS_PROVIDER_"
                    "INVALID_RESPONSE"
                ),
                level="error",
                exception=exc,
                provider="raygan",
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

            log_admin(
                event=(
                    "ADMIN_REQUEST_SMS_PROVIDER_"
                    "UNKNOWN_ERROR"
                ),
                level="error",
                exception=exc,
                provider="raygan",
                phone=masked_phone,
                pattern_id=pattern_id,
            )

            return self._error_response(
                exc,
                "خطای نامشخص در سرویس ریگان.",
            )
