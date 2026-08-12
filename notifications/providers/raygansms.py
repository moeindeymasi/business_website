import random

import requests

from django.conf import (
    settings,
)

from requests.auth import (
    HTTPBasicAuth,
)

from .base import (
    BaseSMSProvider,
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
    # Send
    # =====================================================

    def send(
        self,
        phone,
        message,
    ):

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

            # =================================================
            # Success
            # =================================================

            if data.get("Code") == 0:

                return {
                    "success": True,
                    "provider_message_id": str(
                        data.get("Result")
                    ),
                    "error": "",
                }

            # =================================================
            # Provider Error
            # =================================================

            return {
                "success": False,
                "provider_message_id": "",
                "error": (
                    f"API Error "
                    f"({data.get('Code')}): "
                    f"{data.get(
                        'Message',
                        'خطای نامشخص',
                    )}"
                ),
            }

        # =====================================================
        # Timeout
        # =====================================================

        except requests.exceptions.Timeout as e:

            return self._error_response(
                e,
                (
                    "Timeout Error: "
                    "زمان پاسخگویی سرور ریگان "
                    "به پایان رسید."
                ),
            )

        # =====================================================
        # Connection Error
        # =====================================================

        except requests.exceptions.ConnectionError as e:

            return self._error_response(
                e,
                (
                    "Connection Error: "
                    "ارتباط با سرور ریگان برقرار نشد."
                ),
            )

        # =====================================================
        # HTTP Error
        # =====================================================

        except requests.exceptions.HTTPError as e:

            return self._error_response(
                e,
                f"HTTP Error: {e}",
            )

        # =====================================================
        # Request Error
        # =====================================================

        except requests.exceptions.RequestException as e:

            if settings.SHOW_SMS_PROVIDER_ERRORS:

                return self._error_response(
                    e,
                    f"Request Error: {e}",
                )

        # =====================================================
        # Invalid Response
        # =====================================================

        except ValueError as e:

            if settings.SHOW_SMS_PROVIDER_ERRORS:

                return self._error_response(
                    e,
                    (
                        "پاسخ نامعتبر از "
                        "وب‌سرویس ریگان دریافت شد."
                    ),
                )

        # =====================================================
        # Unknown Error
        # =====================================================

        except Exception as e:

            if settings.SHOW_SMS_PROVIDER_ERRORS:

                return self._error_response(
                    e,
                    f"Unknown Error: {e}",
                )
