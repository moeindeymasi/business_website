from ..models import (
    Product,
)

from rest_framework import (
    serializers,
)

from .product_relations import (
    ProductImageSerializer,
    ProductVariantSerializer,
)

from .options import (
    ProductOptionSerializer,
)

# =========================================================
# Product List
# =========================================================


class ProductListSerializer(
    serializers.ModelSerializer,
):

    url = serializers.SerializerMethodField()

    image = ProductImageSerializer(
        source="primary_image",
        read_only=True,
    )

    class Meta:

        model = Product

        fields = [
            "id",
            "title",
            "slug",
            "short_description",
            "image",
            "url",
        ]

    # =====================================================
    # URL
    # =====================================================

    def get_url(
        self,
        obj,
    ):

        request = self.context.get(
            "request"
        )

        if not request:

            return obj.get_absolute_url()

        return request.build_absolute_uri(
            obj.get_absolute_url()
        )


# =========================================================
# Product Detail
# =========================================================

class ProductDetailSerializer(
    serializers.ModelSerializer,
):

    images = ProductImageSerializer(
        many=True,
        read_only=True,
    )

    options = ProductOptionSerializer(
        many=True,
        read_only=True,
    )

    variants = ProductVariantSerializer(
        many=True,
        read_only=True,
    )

    average_rating = serializers.FloatField(
        read_only=True,
    )

    reviews_count = serializers.IntegerField(
        read_only=True,
    )

    class Meta:

        model = Product

        fields = [
            "id",
            "title",
            "slug",
            "short_description",
            "description",
            "images",
            "categories",
            "options",
            "variants",
            "average_rating",
            "reviews_count",
        ]
