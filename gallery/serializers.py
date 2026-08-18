from .models import (
    GalleryCategory,
    GalleryImage,
)

from rest_framework import (
    serializers,
)


# =========================================================
# Gallery Category
# =========================================================

class GalleryCategorySerializer(
    serializers.ModelSerializer,
):

    class Meta:

        model = GalleryCategory

        fields = [
            "id",
            "name",
            "slug",
        ]


# =========================================================
# Gallery Image
# =========================================================

class GalleryImageListSerializer(
    serializers.ModelSerializer,
):

    categories = GalleryCategorySerializer(
        many=True,
    )

    class Meta:

        model = GalleryImage

        fields = [
            "id",
            "image",
            "alt",
            "categories",
        ]
