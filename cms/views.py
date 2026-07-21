from django.shortcuts import render, get_object_or_404
from rest_framework.generics import ListAPIView, RetrieveAPIView
from . import serializers
from .models import SiteSetting, HeroSlider, StaticPage, FAQ, SocialMedia
from rest_framework.filters import SearchFilter


class SiteSettingDetailAPIView(RetrieveAPIView):

    serializer_class = serializers.SiteSettingDetailSerializer

    def get_object(self):
        return get_object_or_404(SiteSetting)


class HeroSliderListAPIView(ListAPIView):

    serializer_class = serializers.HeroSliderSerializer

    def get_queryset(self):
        return (
            HeroSlider.objects
            .filter(is_active=True)
            .order_by("order")
        )


class StaticPageListAPIView(ListAPIView):

    serializer_class = serializers.StaticPageListSerializer

    def get_queryset(self):
        return (
            StaticPage.objects
            .filter(is_active=True)
            .order_by("title")
        )


class StaticPageDetailAPIView(RetrieveAPIView):

    serializer_class = serializers.StaticPageDetailSerializer
    lookup_field = "slug"

    def get_queryset(self):
        return (
            StaticPage.objects
            .filter(is_active=True)
        )


class FAQListAPIView(ListAPIView):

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


class SocialMediaListAPIView(ListAPIView):

    serializer_class = serializers.SocialMediaSerializer

    def get_queryset(self):
        return (
            SocialMedia.objects
            .filter(is_active=True)
            .order_by("order")
        )
