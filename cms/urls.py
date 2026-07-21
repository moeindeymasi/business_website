from django.urls import path
from . import views

urlpatterns = [

    path(
        "site-settings/",
        views.SiteSettingDetailAPIView.as_view(),
        name="site-settings",
    ),

    path(
        "hero-sliders/",
        views.HeroSliderListAPIView.as_view(),
        name="hero-slider-list",
    ),

    path(
        "pages/",
        views.StaticPageListAPIView.as_view(),
        name="page-list",
    ),

    path(
        "pages/<str:slug>/",
        views.StaticPageDetailAPIView.as_view(),
        name="page-detail",
    ),

    path(
        "faqs/",
        views.FAQListAPIView.as_view(),
        name="faq-list",
    ),

    path(
        "social-medias/",
        views.SocialMediaListAPIView.as_view(),
        name="social-media-list",
    ),

]
