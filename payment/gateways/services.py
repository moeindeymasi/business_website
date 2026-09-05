from django.conf import (
    settings,
)

from .providers import (
    ZarinpalGateway,
)


class PaymentGatewayService:

    # =====================================================
    # Provider
    # =====================================================

    @staticmethod
    def get_provider(
        gateway_name=None,
    ):

        gateway_name = (
            gateway_name
            or
            settings.PAYMENT_PROVIDER
        )

        if gateway_name == "zarinpal":

            return ZarinpalGateway()

        raise ValueError(
            f"Unknown Payment Gateway: "
            f"{gateway_name}"
        )
