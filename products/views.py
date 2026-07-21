from django.shortcuts import render
from rest_framework.generics import ListAPIView, RetrieveAPIView
from .models import Product, ProductImage
from . import serializers
from django.db.models import Prefetch
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter
from django_filters import rest_framework as filters
from common.pagination import DefaultPagination


class ProductFilter(filters.FilterSet):
    category = filters.CharFilter(
        field_name="categories__slug"
    )

    class Meta:
        model = Product
        fields = [
            "category",
        ]


class ProductListAPIView(ListAPIView):

    serializer_class = serializers.ProductListSerializer

    pagination_class = DefaultPagination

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


class ProductDetailAPIView(RetrieveAPIView):

    serializer_class = serializers.ProductDetailSerializer
    lookup_field = "slug"

    def get_queryset(self):
        return (
            Product.objects
            .filter(is_active=True)
            .prefetch_related("images")
        )
