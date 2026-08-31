from .base import (
    PaymentGateway,
)


class ZarinpalGateway(
    PaymentGateway,
):

    def request_payment(
        self,
        amount,
        callback_url,
        order_id,
    ):

        # TODO: اتصال واقعی به API زرین‌پال (Zarinpal Merchant ID)

        return {
            "authority": "TEMP_AUTHORITY_123456",
            "payment_url": (
                "https://sandbox.zarinpal.com/pg/StartPay/TEMP_AUTHORITY_123456"
            ),
        }

    def verify(
        self,
        authority,
        amount,
    ):

        # TODO: فراخوانی API verify زرین‌پال

        return {
            "success": True,
            "reference_id": "12345678",
        }
