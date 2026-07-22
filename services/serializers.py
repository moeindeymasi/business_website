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
    url = serializers.SerializerMethodField()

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
            "url",
        ]

    def get_url(self, obj):
        request = self.context.get('request')
        return request.build_absolute_uri(obj.get_absolute_url())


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
