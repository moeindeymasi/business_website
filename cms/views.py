from . import (
    serializers,
)

from common.mixins.responses import (
    BaseResponseMixin,
)

from rest_framework.generics import (
    ListAPIView,
    RetrieveAPIView,
)

from rest_framework.filters import (
    SearchFilter,
)

from django.shortcuts import (
    get_object_or_404,
)

from .models import (
    FAQ,
    HeroSlider,
    SiteSetting,
    SocialMedia,
    StaticPage,
)

# =========================================================
# Site Setting Detail
# =========================================================


class SiteSettingDetailAPIView(
    BaseResponseMixin,
    RetrieveAPIView,
):

    success_detail = (
        ".تنظیمات سایت با موفقیت دریافت شد"
    )

    serializer_class = (
        serializers.SiteSettingDetailSerializer
    )

    def get_object(self):

        return get_object_or_404(
            SiteSetting
        )


# =========================================================
# Hero Slider List
# =========================================================

class HeroSliderListAPIView(
    BaseResponseMixin,
    ListAPIView,
):

    success_detail = (
        ".اسلایدر ها با موفقیت دریافت شدند"
    )

    serializer_class = (
        serializers.HeroSliderListSerializer
    )

    def get_queryset(self):

        return (
            HeroSlider.objects
            .filter(
                is_active=True,
            )
            .order_by(
                "order",
            )
        )


# =========================================================
# Static Page List
# =========================================================

class StaticPageListAPIView(
    BaseResponseMixin,
    ListAPIView,
):

    success_detail = (
        ".صفحات ثابت با موفقیت دریافت شدند"
    )

    serializer_class = (
        serializers.StaticPageListSerializer
    )

    def get_queryset(self):

        return (
            StaticPage.objects
            .filter(
                is_active=True,
            )
            .order_by(
                "title",
            )
        )


# =========================================================
# Static Page Detail
# =========================================================

class StaticPageDetailAPIView(
    BaseResponseMixin,
    RetrieveAPIView,
):

    success_detail = (
        ".صفحه ثابت با موفقیت دریافت شد"
    )

    serializer_class = (
        serializers.StaticPageDetailSerializer
    )

    lookup_field = "slug"

    def get_queryset(self):

        return (
            StaticPage.objects
            .filter(
                is_active=True,
            )
        )


# =========================================================
# FAQ List
# =========================================================

class FAQListAPIView(
    BaseResponseMixin,
    ListAPIView,
):

    success_detail = (
        ".سوالات متداول با موفقیت دریافت شدند"
    )

    serializer_class = (
        serializers.FAQListSerializer
    )

    filter_backends = [
        SearchFilter,
    ]

    search_fields = [
        "question",
        "answer",
    ]

    def get_queryset(self):

        return (
            FAQ.objects
            .filter(
                is_active=True,
            )
            .order_by(
                "order",
            )
        )


# =========================================================
# Social Media List
# =========================================================

class SocialMediaListAPIView(
    BaseResponseMixin,
    ListAPIView,
):

    success_detail = (
        ".شبکه های اجتماعی با موفقیت دریافت شدند"
    )

    serializer_class = (
        serializers.SocialMediaListSerializer
    )

    def get_queryset(self):

        return (
            SocialMedia.objects
            .filter(
                is_active=True,
            )
            .order_by(
                "order",
            )
        )
