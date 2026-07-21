from django.shortcuts import render
from rest_framework.generics import ListAPIView, RetrieveAPIView
from .models import Service, ServiceImage
from . import serializers
from django.db.models import Prefetch
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter
from django_filters import rest_framework as filters
from common.pagination import DefaultPagination


class ServiceFilter(filters.FilterSet):
    category = filters.CharFilter(
        field_name="categories__slug"
    )

    class Meta:
        model = Service
        fields = [
            "category",
        ]


class ServiceListAPIView(ListAPIView):

    serializer_class = serializers.ServiceListSerializer

    pagination_class = DefaultPagination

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


class ServiceDetailAPIView(RetrieveAPIView):

    serializer_class = serializers.ServiceDetailSerializer
    lookup_field = "slug"

    def get_queryset(self):
        return (
            Service.objects
            .filter(is_active=True)
            .prefetch_related("images")
        )
