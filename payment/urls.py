from django.urls import (
    path,
)

from . import (
    views,
)


urlpatterns = [

    path(
        "<int:order_id>/payment-attempts/",
        views.PaymentAttemptCreateAPIView.as_view(),
        name="payment-attempt-create",
    ),
    path(
        "payment-attempts/<int:attempt_id>/initiate/",
        views.PaymentAttemptInitiateAPIView.as_view(),
        name="payment-attempt-initiate",
    ),
    path(
        "payments/callback/<str:gateway_name>/",
        views.PaymentCallbackAPIView.as_view(),
        name="payment-callback",
    ),
]
