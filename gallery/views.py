from django.shortcuts import render
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter
from rest_framework.generics import ListAPIView
from .models import GalleryImage
from .serializers import GalleryImageSerializer
from django_filters import rest_framework as filters
from common.pagination import DefaultNumberPagination, DefaultCursorPagination
from rest_framework_extensions.cache.mixins import CacheResponseMixin
from .key_constructors import (
    GalleryListKeyConstructor,
)


class GalleryImageFilter(filters.FilterSet):
    category = filters.CharFilter(
        field_name="categories__slug"
    )

    class Meta:
        model = GalleryImage
        fields = ["category"]


class GalleryImageListAPIView(CacheResponseMixin, ListAPIView):
    list_cache_timeout = 60 * 15
    list_cache_key_func = GalleryListKeyConstructor()

    serializer_class = GalleryImageSerializer

    pagination_class = DefaultCursorPagination

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
    ]

    filterset_class = GalleryImageFilter

    search_fields = [
        "alt",
    ]

    def get_queryset(self):
        return (
            GalleryImage.objects
            .filter(is_active=True)
            .prefetch_related("categories")
            .order_by("-created_date")
        )
