from .models import (
    Service,
    ServiceImage,
)

from rest_framework import (
    serializers,
)


# =========================================================
# Service Image
# =========================================================

class ServiceImageSerializer(
    serializers.ModelSerializer,
):

    class Meta:

        model = ServiceImage

        fields = [
            "id",
            "image",
            "alt",
        ]


# =========================================================
# Service List
# =========================================================

class ServiceListSerializer(
    serializers.ModelSerializer,
):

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

        return request.build_absolute_uri(
            obj.get_absolute_url()
        )


# =========================================================
# Service Detail
# =========================================================

class ServiceDetailSerializer(
    serializers.ModelSerializer,
):

    images = ServiceImageSerializer(
        many=True,
        read_only=True,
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
            "categories",
        ]
