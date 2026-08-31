from abc import (
    ABC,
    abstractmethod,
)


class PaymentGateway(
    ABC,
):

    @abstractmethod
    def request(
        self,
        amount,
        callback_url,
    ):
        pass

    @abstractmethod
    def verify(
        self,
        authority,
        amount,
    ):
        pass
