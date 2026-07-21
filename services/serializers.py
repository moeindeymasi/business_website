from rest_framework import serializers
from .models import Service, ServiceImage


class ServiceImageSerializer(serializers.ModelSerializer):

    class Meta:
        model = ServiceImage
        fields = [
            "id",
            "image",
            "alt",
        ]


class ServiceListSerializer(serializers.ModelSerializer):

    image = ServiceImageSerializer(
        source="primary_image",
        read_only=True,
    )

    class Meta:
        model = Service
        fields = [
            "id",
            "title",
            "slug",
            "short_description",
            "image",
        ]


class ServiceDetailSerializer(serializers.ModelSerializer):

    images = ServiceImageSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Service
        fields = [
            "id",
            "title",
            "slug",
            "short_description",
            "description",
            "images",
        ]
