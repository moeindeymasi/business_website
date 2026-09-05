from decimal import (
    Decimal,
)

import requests

from django.conf import (
    settings,
)

from .base import (
    PaymentGateway,
)


class ZarinpalGateway(
    PaymentGateway,
):

    REQUEST_TIMEOUT = 15

    # =====================================================
    # API Base URL
    # =====================================================

    @staticmethod
    def get_api_base_url():

        if settings.ZARINPAL_SANDBOX:

            return (
                "https://sandbox.zarinpal.com"
            )

        return (
            "https://api.zarinpal.com"
        )

    # =====================================================
    # Payment URL
    # =====================================================

    @staticmethod
    def get_payment_url(
        authority,
    ):

        if settings.ZARINPAL_SANDBOX:

            return (
                "https://sandbox.zarinpal.com"
                f"/pg/StartPay/{authority}"
            )

        return (
            "https://www.zarinpal.com"
            f"/pg/StartPay/{authority}"
        )

    # =====================================================
    # Request Payment
    # =====================================================

    def request_payment(
        self,
        amount,
        callback_url,
        order_id,
        description=None,
        metadata=None,
    ):

        merchant_id = (
            settings.ZARINPAL_MERCHANT_ID
        )

        if not merchant_id:

            raise ValueError(
                "ZarinPal Merchant ID is not configured."
            )

        amount = int(
            Decimal(amount) * 10
        )

        payload = {

            "merchant_id": merchant_id,

            "amount": amount,

            "description": (
                description
                or
                f"پرداخت سفارش {order_id}"
            ),

            "callback_url": callback_url,
        }

        if metadata:

            payload["metadata"] = metadata

        url = (
            self.get_api_base_url()
            +
            "/pg/v4/payment/request.json"
        )

        try:

            response = requests.post(
                url,
                json=payload,
                headers={
                    "Content-Type": (
                        "application/json"
                    ),
                    "Accept": (
                        "application/json"
                    ),
                },
                timeout=self.REQUEST_TIMEOUT,
            )

            response.raise_for_status()

        except requests.RequestException as exc:

            raise RuntimeError(
                "خطا در ارتباط با زرین‌پال."
            ) from exc

        try:

            result = response.json()

        except ValueError as exc:

            raise RuntimeError(
                "پاسخ نامعتبر از زرین‌پال دریافت شد."
            ) from exc

        errors = result.get(
            "errors"
        )

        if errors:

            raise RuntimeError(
                f"خطای زرین‌پال: "
                f"{errors.get('message', 'Unknown error')}"
            )

        data = result.get(
            "data"
        ) or {}

        code = data.get(
            "code"
        )

        if code != 100:

            raise RuntimeError(
                f"خطای درخواست پرداخت زرین‌پال: "
                f"{code}"
            )

        authority = data.get(
            "authority"
        )

        if not authority:

            raise RuntimeError(
                "زرین‌پال Authority معتبری برنگرداند."
            )

        return {
            "authority": authority,

            "payment_url": (
                self.get_payment_url(
                    authority
                )
            ),

            "raw_response": result,
        }

    # =====================================================
    # Verify Payment
    # =====================================================

    def verify(
        self,
        authority,
        amount,
    ):

        merchant_id = (
            settings.ZARINPAL_MERCHANT_ID
        )

        if not merchant_id:

            raise ValueError(
                "ZarinPal Merchant ID is not configured."
            )

        amount = int(
            Decimal(amount)
        )

        payload = {

            "merchant_id": merchant_id,

            "authority": authority,

            "amount": amount,
        }

        url = (
            self.get_api_base_url()
            +
            "/pg/v4/payment/verify.json"
        )

        try:

            response = requests.post(
                url,
                json=payload,
                headers={
                    "Content-Type": (
                        "application/json"
                    ),
                    "Accept": (
                        "application/json"
                    ),
                },
                timeout=self.REQUEST_TIMEOUT,
            )

            response.raise_for_status()

        except requests.RequestException as exc:

            raise RuntimeError(
                "خطا در ارتباط با زرین‌پال هنگام Verify."
            ) from exc

        try:

            result = response.json()

        except ValueError as exc:

            raise RuntimeError(
                "پاسخ نامعتبر از زرین‌پال هنگام Verify."
            ) from exc

        errors = result.get(
            "errors"
        )

        if errors:

            return {
                "success": False,

                "code": errors.get(
                    "code"
                ),

                "message": errors.get(
                    "message"
                ),

                "raw_response": result,
            }

        data = result.get(
            "data"
        ) or {}

        code = data.get(
            "code"
        )

        # 100 = payment verified
        # 101 = already verified

        if code in [
            100,
            101,
        ]:

            return {
                "success": True,

                "code": code,

                "reference_id": data.get(
                    "ref_id"
                ),

                "raw_response": result,
            }

        return {
            "success": False,

            "code": code,

            "message": data.get(
                "message"
            ),

            "raw_response": result,
        }
