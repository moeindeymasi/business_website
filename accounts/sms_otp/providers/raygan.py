import random

import requests

from django.conf import (
    settings,
)

from requests.auth import (
    HTTPBasicAuth,
)

from .base import (
    BaseOtpSMSProvider,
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
                settings.RAYGAN_OTP_PATTERN_ID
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
        """
        ارسال پیامک Pattern از طریق Raygan.

        Message:

        @AccessHash@PatternId@Token1@Token2@...

        برای OTP مثلاً:

        @AccessHash@PatternId@123456
        """

        access_hash = (
            settings.RAYGAN_ACCESS_HASH
        )

        normalized_tokens = [
            (
                str(token).strip()
                if str(token).strip()
                else "-"
            )
            for token in tokens
        ]

        message = "@".join(
            [
                "",
                access_hash,
                pattern_id,
                *normalized_tokens,
            ]
        )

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

        try:

            response = requests.post(
                self.BASE_URL,
                json=payload,
                auth=HTTPBasicAuth(
                    settings.RAYGAN_SMS_USERNAME,
                    settings.RAYGAN_SMS_PASSWORD,
                ),
                timeout=15,
            )

            response.raise_for_status()

            data = response.json()

            if data.get("Code") == 0:

                return {
                    "success": True,
                    "provider_message_id": str(
                        data.get(
                            "Result",
                            "",
                        )
                    ),
                    "error": "",
                }

            return {
                "success": False,
                "provider_message_id": "",
                "error": (
                    f"API Error ({data.get('Code')}): "
                    f"{data.get('Message', 'خطای نامشخص')}"
                ),
            }

        except requests.exceptions.Timeout as e:

            return self._error_response(
                e,
                (
                    "Timeout Error: "
                    "زمان پاسخگویی سرور ریگان "
                    "به پایان رسید."
                ),
            )

        except requests.exceptions.ConnectionError as e:

            return self._error_response(
                e,
                (
                    "Connection Error: "
                    "ارتباط با سرور ریگان برقرار نشد."
                ),
            )

        except requests.exceptions.HTTPError as e:

            return self._error_response(
                e,
                f"HTTP Error: {e}",
            )

        except requests.exceptions.RequestException as e:

            return self._error_response(
                e,
                (
                    "Request Error: "
                    "خطا در ارسال درخواست به ریگان."
                ),
            )

        except ValueError as e:

            return self._error_response(
                e,
                (
                    "پاسخ نامعتبر از وب‌سرویس "
                    "ریگان دریافت شد."
                ),
            )

        except Exception as e:

            return self._error_response(
                e,
                "خطای نامشخص در سرویس ریگان.",
            )
