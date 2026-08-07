from django.shortcuts import render
from rest_framework.generics import ListAPIView, RetrieveAPIView
from .models import Product, ProductImage
from . import serializers
from django.db.models import Prefetch
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter
from django_filters import rest_framework as filters
from common.pagination import DefaultNumberPagination, DefaultCursorPagination
from rest_framework_extensions.cache.mixins import CacheResponseMixin
from .key_constructors import (
    ProductListKeyConstructor,
    ProductDetailKeyConstructor,
)
from common.mixins import BaseResponseMixin


class ProductFilter(filters.FilterSet):
    category = filters.CharFilter(
        field_name="categories__slug"
    )

    class Meta:
        model = Product
        fields = [
            "category",
        ]


class ProductListAPIView(
    BaseResponseMixin,
    CacheResponseMixin,
    ListAPIView
):
    list_cache_timeout = 60 * 15
    list_cache_key_func = ProductListKeyConstructor()

    success_detail = ".محصولات با موفقیت دریافت شدند"

    serializer_class = serializers.ProductListSerializer

    pagination_class = DefaultCursorPagination

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
    ]

    filterset_class = ProductFilter

    search_fields = [
        "title",
        "short_description",
        "description",
    ]

    def get_queryset(self):
        return (
            Product.objects
            .filter(is_active=True)
            .prefetch_related(
                "categories",
                Prefetch(
                    "images",
                    queryset=ProductImage.objects.filter(
                        is_primary=True
                    ),
                )
            )
            .order_by("-created_date")
        )


class ProductDetailAPIView(
    BaseResponseMixin,
    CacheResponseMixin,
    RetrieveAPIView
):
    object_cache_timeout = 60 * 60 * 2
    object_cache_key_func = ProductDetailKeyConstructor()

    success_detail = ".محصول با موفقیت دریافت شد"

    serializer_class = serializers.ProductDetailSerializer
    lookup_field = "slug"

    def get_queryset(self):
        return (
            Product.objects
            .filter(is_active=True)
            .prefetch_related("images")
        )
