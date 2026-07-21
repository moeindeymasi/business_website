from django.urls import path
from . import views

urlpatterns = [
    path(
        "",
        views.ProductListAPIView.as_view(),
        name="product-list",
    ),
    path(
        "<str:slug>/",
        views.ProductDetailAPIView.as_view(),
        name="product-detail",
    ),
]
