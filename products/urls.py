from django.urls import path
from . import views

urlpatterns = [
    # دیدن لیست محصولات
    path(
        "",
        views.ProductListAPIView.as_view(),
        name="product-list",
    ),
    # دیدن جزییات محصول
    path(
        "<str:slug>/",
        views.ProductDetailAPIView.as_view(),
        name="product-detail",
    ),
]
