from abc import (
    ABC,
    abstractmethod,
)


class PaymentGateway(
    ABC,
):

    # =====================================================
    # Request Payment
    # =====================================================

    @abstractmethod
    def request_payment(
        self,
        amount,
        callback_url,
        order_id,
        description=None,
        metadata=None,
    ):
        pass

    # =====================================================
    # Verify Payment
    # =====================================================

    @abstractmethod
    def verify(
        self,
        authority,
        amount,
    ):
        pass
