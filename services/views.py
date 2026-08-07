from django.shortcuts import render
from rest_framework.generics import ListAPIView, RetrieveAPIView
from .models import Service, ServiceImage
from . import serializers
from django.db.models import Prefetch
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter
from django_filters import rest_framework as filters
from common.pagination import DefaultNumberPagination, DefaultCursorPagination
from rest_framework_extensions.cache.mixins import CacheResponseMixin
from .key_constructors import (
    ServiceListKeyConstructor,
    ServiceDetailKeyConstructor,
)
from common.mixins import BaseResponseMixin


class ServiceFilter(filters.FilterSet):
    category = filters.CharFilter(
        field_name="categories__slug"
    )

    class Meta:
        model = Service
        fields = [
            "category",
        ]


class ServiceListAPIView(
    BaseResponseMixin,
    CacheResponseMixin,
    ListAPIView
):
    list_cache_timeout = 60 * 15
    list_cache_key_func = ServiceListKeyConstructor()

    success_detail = ".سرویس ها با موفقیت دریافت شدند"

    serializer_class = serializers.ServiceListSerializer

    pagination_class = DefaultCursorPagination

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
    ]

    filterset_class = ServiceFilter

    search_fields = [
        "title",
        "short_description",
        "description",
    ]

    def get_queryset(self):
        return (
            Service.objects
            .filter(is_active=True)
            .prefetch_related(
                "categories",
                Prefetch(
                    "images",
                    queryset=ServiceImage.objects.filter(
                        is_primary=True
                    ),
                )
            )
            .order_by("-created_date")
        )


class ServiceDetailAPIView(
    BaseResponseMixin,
    CacheResponseMixin,
    RetrieveAPIView
):
    object_cache_timeout = 60 * 60 * 2
    object_cache_key_func = ServiceDetailKeyConstructor()

    success_detail = ".سرویس با موفقیت دریافت شد"

    serializer_class = serializers.ServiceDetailSerializer
    lookup_field = "slug"

    def get_queryset(self):
        return (
            Service.objects
            .filter(is_active=True)
            .prefetch_related("images")
        )
