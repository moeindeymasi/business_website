from django.conf import (
    settings,
)

from common.utils.logger import (
    log_payment,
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

        log_payment(
            event="PAYMENT_GATEWAY_PROVIDER_RESOLUTION_STARTED",
            changes={
                "gateway": {
                    "old": None,
                    "new": gateway_name,
                },
            },
        )

        if gateway_name == "zarinpal":

            provider = (
                ZarinpalGateway()
            )

            log_payment(
                event="PAYMENT_GATEWAY_PROVIDER_SELECTED",
                status="success",
                changes={
                    "gateway": {
                        "old": None,
                        "new": gateway_name,
                    },
                },
            )

            return provider

        log_payment(
            event="PAYMENT_GATEWAY_PROVIDER_NOT_SUPPORTED",
            status="failed",
            changes={
                "gateway": {
                    "old": None,
                    "new": gateway_name,
                },
            },
            level="error",
        )

        raise ValueError(
            f"Unknown Payment Gateway: "
            f"{gateway_name}"
        )
