from django.shortcuts import render
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter
from rest_framework.generics import ListAPIView
from .models import GalleryImage
from .serializers import GalleryImageSerializer
from django_filters import rest_framework as filters
from common.pagination import DefaultPagination


class GalleryImageFilter(filters.FilterSet):
    category = filters.CharFilter(
        field_name="categories__slug"
    )

    class Meta:
        model = GalleryImage
        fields = ["category"]


class GalleryImageListAPIView(ListAPIView):
    serializer_class = GalleryImageSerializer

    pagination_class = DefaultPagination

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
    ]

    # filterset_fields = [
    #     "categories__slug",
    # ]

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
