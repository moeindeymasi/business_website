from django.urls import (
    path,
)

from . import (
    views,
)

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
    # دیدن لیست نظرات محصول
    path(
        "products/<slug:slug>/reviews/",
        views.ProductReviewListAPIView.as_view(),
        name="product-review-list",
    ),
    # ایجاد نظر برای محصول
    path(
        "products/<slug:slug>/reviews/create/",
        views.ProductReviewCreateAPIView.as_view(),
        name="product-review-create",
    ),
    # دیدن لیست سوالات محصول
    path(
        "products/<slug:slug>/questions/",
        views.ProductQuestionListAPIView.as_view(),
        name="product-question-list",
    ),
    # ایجاد سوال برای محصول
    path(
        "products/<slug:slug>/questions/create/",
        views.ProductQuestionCreateAPIView.as_view(),
        name="product-question-create",
    ),
    # ایجاد پاسخ برای سوال محصول
    path(
        "products/questions/<int:pk>/replies/",
        views.ProductQuestionReplyCreateAPIView.as_view(),
        name="product-question-reply-create",
    ),
    # دیدن لیست محصولات دیده شده
    path(
        "products/viewed/",
        views.ViewedProductListAPIView.as_view(),
        name="viewed-products",
    ),
    # ثبت مشاهده محصول کاربر
    path(
        "products/<slug:slug>/view/",
        views.ProductViewAPIView.as_view(),
        name="product-view",
    ),
]
