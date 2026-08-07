from django.shortcuts import render, get_object_or_404
from rest_framework.generics import ListAPIView, RetrieveAPIView
from . import serializers
from .models import SiteSetting, HeroSlider, StaticPage, FAQ, SocialMedia
from rest_framework.filters import SearchFilter
from common.mixins import BaseResponseMixin


class SiteSettingDetailAPIView(BaseResponseMixin, RetrieveAPIView):

    success_detail = ".تنظیمات سایت با موفقیت دریافت شد"

    serializer_class = serializers.SiteSettingDetailSerializer

    def get_object(self):
        return get_object_or_404(SiteSetting)


class HeroSliderListAPIView(BaseResponseMixin, ListAPIView):

    success_detail = ".اسلایدر ها با موفقیت دریافت شدند"

    serializer_class = serializers.HeroSliderSerializer

    def get_queryset(self):
        return (
            HeroSlider.objects
            .filter(is_active=True)
            .order_by("order")
        )


class StaticPageListAPIView(BaseResponseMixin, ListAPIView):

    success_detail = ".صفحات ثابت با موفقیت دریافت شدند"

    serializer_class = serializers.StaticPageListSerializer

    def get_queryset(self):
        return (
            StaticPage.objects
            .filter(is_active=True)
            .order_by("title")
        )


class StaticPageDetailAPIView(BaseResponseMixin, RetrieveAPIView):

    success_detail = ".صفحه ثابت با موفقیت دریافت شد"

    serializer_class = serializers.StaticPageDetailSerializer
    lookup_field = "slug"

    def get_queryset(self):
        return (
            StaticPage.objects
            .filter(is_active=True)
        )


class FAQListAPIView(BaseResponseMixin, ListAPIView):

    success_detail = ".سوالات متداول با موفقیت دریافت شدند"

    serializer_class = serializers.FAQSerializer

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
            .filter(is_active=True)
            .order_by("order")
        )


class SocialMediaListAPIView(BaseResponseMixin, ListAPIView):

    success_detail = ".شبکه های اجتماعی با موفقیت دریافت شدند"

    serializer_class = serializers.SocialMediaSerializer

    def get_queryset(self):
        return (
            SocialMedia.objects
            .filter(is_active=True)
            .order_by("order")
        )
