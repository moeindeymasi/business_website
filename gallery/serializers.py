from rest_framework import serializers
from .models import GalleryCategory, GalleryImage


class GalleryCategorySerializer(serializers.ModelSerializer):

    class Meta:
        model = GalleryCategory
        fields = [
            "id",
            "name",
            "slug",
        ]


class GalleryImageSerializer(serializers.ModelSerializer):
    categories = GalleryCategorySerializer(many=True)

    class Meta:
        model = GalleryImage
        fields = [
            "id",
            "image",
            "alt",
            "categories",
        ]
