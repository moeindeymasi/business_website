from django.urls import (
    path,
)

from . import (
    views,
)

urlpatterns = [
    # گرفتن جزییات تنطیمات سایت توسط فرانت
    path(
        "site-settings/",
        views.SiteSettingDetailAPIView.as_view(),
        name="site-settings",
    ),
    # گرفتن لیست اسلاید ها توسط فرانت
    path(
        "hero-sliders/",
        views.HeroSliderListAPIView.as_view(),
        name="hero-slider-list",
    ),
    # گرفتن لیست صفحات static توسط فرانت
    path(
        "pages/",
        views.StaticPageListAPIView.as_view(),
        name="page-list",
    ),
    # گرفتن جزییات صفحات static توسط فرانت
    path(
        "pages/<str:slug>/",
        views.StaticPageDetailAPIView.as_view(),
        name="page-detail",
    ),
    # گرفتن لیست قوانین (FAQ) توسط فرانت
    path(
        "faqs/",
        views.FAQListAPIView.as_view(),
        name="faq-list",
    ),
    # گرفتن لیست social media توسط فرانت
    path(
        "social-medias/",
        views.SocialMediaListAPIView.as_view(),
        name="social-media-list",
    ),
]
