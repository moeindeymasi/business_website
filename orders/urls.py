from django.urls import (
    path,
)

from . import (
    views,
)


urlpatterns = [

    # Availability Requests
    path(
        "availability-requests/",
        views.AvailabilityRequestListAPIView.as_view(),
        name="availability-request-list",
    ),
    path(
        "availability-requests/create/",
        views.AvailabilityRequestCreateAPIView.as_view(),
        name="availability-request-create",
    ),

    # PreInvoice
    path(
        "pre-invoices/<int:pk>/",
        views.PreInvoiceDetailAPIView.as_view(),
        name="preinvoice-detail",
    ),
    path(
        "pre-invoices/<int:pk>/convert/",
        views.PreInvoiceConvertAPIView.as_view(),
        name="preinvoice-convert",
    ),

    # Checkout
    path(
        "checkout/",
        views.CheckoutAPIView.as_view(),
        name="checkout",
    ),
    path(
        "availability-requests/<int:pk>/checkout/",
        views.AvailabilityRequestCheckoutAPIView.as_view(),
        name="availability-request-checkout",
    ),

    # Orders
    path(
        "",
        views.OrderListAPIView.as_view(),
        name="order-list",
    ),
    path(
        "<int:pk>/",
        views.OrderDetailAPIView.as_view(),
        name="order-detail",
    ),
]
