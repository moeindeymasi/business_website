from decimal import (
    Decimal,
)

import requests

from django.conf import (
    settings,
)

from common.utils.logger import (
    log_payment,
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

        log_payment(
            event="ZARINPAL_PAYMENT_REQUEST_STARTED",
            object_id=order_id,
            changes={
                "amount": {
                    "old": None,
                    "new": str(amount),
                },
                "sandbox": {
                    "old": None,
                    "new": settings.ZARINPAL_SANDBOX,
                },
            },
        )

        merchant_id = (
            settings.ZARINPAL_MERCHANT_ID
        )

        if not merchant_id:

            log_payment(
                event="ZARINPAL_PAYMENT_REQUEST_CONFIGURATION_ERROR",
                object_id=order_id,
                status="failed",
                changes={
                    "merchant_id_configured": {
                        "old": None,
                        "new": False,
                    },
                },
                level="error",
            )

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

            log_payment(
                event="ZARINPAL_PAYMENT_REQUEST_CONNECTION_ERROR",
                object_id=order_id,
                status="failed",
                exception=exc,
                changes={
                    "amount": {
                        "old": None,
                        "new": str(amount),
                    },
                },
                level="error",
            )

            raise RuntimeError(
                "خطا در ارتباط با زرین‌پال."
            ) from exc

        try:

            result = response.json()

        except ValueError as exc:

            log_payment(
                event="ZARINPAL_PAYMENT_REQUEST_INVALID_RESPONSE",
                object_id=order_id,
                status="failed",
                exception=exc,
                changes={
                    "response_status_code": {
                        "old": None,
                        "new": response.status_code,
                    },
                },
                level="error",
            )

            raise RuntimeError(
                "پاسخ نامعتبر از زرین‌پال دریافت شد."
            ) from exc

        errors = result.get(
            "errors"
        )

        if errors:

            error_code = errors.get(
                "code"
            )

            log_payment(
                event="ZARINPAL_PAYMENT_REQUEST_REJECTED",
                object_id=order_id,
                status="failed",
                changes={
                    "response_code": {
                        "old": None,
                        "new": error_code,
                    },
                },
                level="error",
            )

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

            log_payment(
                event="ZARINPAL_PAYMENT_REQUEST_FAILED",
                object_id=order_id,
                status="failed",
                changes={
                    "response_code": {
                        "old": None,
                        "new": code,
                    },
                },
                level="error",
            )

            raise RuntimeError(
                f"خطای درخواست پرداخت زرین‌پال: "
                f"{code}"
            )

        authority = data.get(
            "authority"
        )

        if not authority:

            log_payment(
                event="ZARINPAL_PAYMENT_REQUEST_INVALID_AUTHORITY",
                object_id=order_id,
                status="failed",
                changes={
                    "response_code": {
                        "old": None,
                        "new": code,
                    },
                    "authority_received": {
                        "old": None,
                        "new": False,
                    },
                },
                level="error",
            )

            raise RuntimeError(
                "زرین‌پال Authority معتبری برنگرداند."
            )

        log_payment(
            event="ZARINPAL_PAYMENT_REQUEST_SUCCEEDED",
            object_id=order_id,
            status="success",
            changes={
                "response_code": {
                    "old": None,
                    "new": code,
                },
                "authority_received": {
                    "old": None,
                    "new": True,
                },
                "sandbox": {
                    "old": None,
                    "new": settings.ZARINPAL_SANDBOX,
                },
            },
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

        log_payment(
            event="ZARINPAL_PAYMENT_VERIFY_STARTED",
            changes={
                "amount": {
                    "old": None,
                    "new": str(amount),
                },
                "sandbox": {
                    "old": None,
                    "new": settings.ZARINPAL_SANDBOX,
                },
            },
        )

        merchant_id = (
            settings.ZARINPAL_MERCHANT_ID
        )

        if not merchant_id:

            log_payment(
                event="ZARINPAL_PAYMENT_VERIFY_CONFIGURATION_ERROR",
                status="failed",
                changes={
                    "merchant_id_configured": {
                        "old": None,
                        "new": False,
                    },
                },
                level="error",
            )

            raise ValueError(
                "ZarinPal Merchant ID is not configured."
            )

        amount = int(
            Decimal(amount) * 10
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

            log_payment(
                event="ZARINPAL_PAYMENT_VERIFY_CONNECTION_ERROR",
                status="failed",
                exception=exc,
                changes={
                    "amount": {
                        "old": None,
                        "new": str(amount),
                    },
                },
                level="error",
            )

            raise RuntimeError(
                "خطا در ارتباط با زرین‌پال هنگام Verify."
            ) from exc

        try:

            result = response.json()

        except ValueError as exc:

            log_payment(
                event="ZARINPAL_PAYMENT_VERIFY_INVALID_RESPONSE",
                status="failed",
                exception=exc,
                changes={
                    "response_status_code": {
                        "old": None,
                        "new": response.status_code,
                    },
                },
                level="error",
            )

            raise RuntimeError(
                "پاسخ نامعتبر از زرین‌پال هنگام Verify."
            ) from exc

        errors = result.get(
            "errors"
        )

        if errors:

            error_code = errors.get(
                "code"
            )

            log_payment(
                event="ZARINPAL_PAYMENT_VERIFY_REJECTED",
                status="failed",
                changes={
                    "response_code": {
                        "old": None,
                        "new": error_code,
                    },
                },
                level="warning",
            )

            return {
                "success": False,

                "code": error_code,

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

            reference_id = data.get(
                "ref_id"
            )

            log_payment(
                event="ZARINPAL_PAYMENT_VERIFY_SUCCEEDED",
                status="success",
                changes={
                    "response_code": {
                        "old": None,
                        "new": code,
                    },
                    "reference_received": {
                        "old": None,
                        "new": bool(
                            reference_id
                        ),
                    },
                    "already_verified": {
                        "old": False,
                        "new": code == 101,
                    },
                },
            )

            return {
                "success": True,

                "code": code,

                "reference_id": reference_id,

                "raw_response": result,
            }

        log_payment(
            event="ZARINPAL_PAYMENT_VERIFY_FAILED",
            status="failed",
            changes={
                "response_code": {
                    "old": None,
                    "new": code,
                },
            },
            level="warning",
        )

        return {
            "success": False,

            "code": code,

            "message": data.get(
                "message"
            ),

            "raw_response": result,
        }
