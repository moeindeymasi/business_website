from .providers import (
    ZarinpalGateway,
)

from django.conf import (
    settings,
)


class PaymentGatewayService:

    # =====================================================
    # Provider
    # =====================================================

    @staticmethod
    def get_provider(
        gateway_name,
    ):

        if gateway_name:

            if gateway_name == "zarinpal":

                return ZarinpalGateway()

        if (
            settings.PAYMENT_PROVIDER
            == "zarinpal"
        ):

            return ZarinpalGateway()

        raise ValueError(
            "Unknown Payment Gateway"
        )
