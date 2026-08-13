from ..models import (
    ProductImage,
    ProductVariant,
    ProductReview,
    ProductQuestion,
    ProductQuestionReply,
)

from rest_framework import (
    serializers,
)

from .options import (
    ProductOptionValueSerializer,
)

# =========================================================
# Image
# =========================================================


class ProductImageSerializer(
    serializers.ModelSerializer,
):

    option_value = (
        ProductOptionValueSerializer(
            read_only=True,
        )
    )

    class Meta:

        model = ProductImage

        fields = [
            "id",
            "image",
            "alt",
            "option_value",
            "is_primary",
        ]


# =========================================================
# Variant
# =========================================================

class ProductVariantSerializer(
    serializers.ModelSerializer,
):

    option_values = (
        ProductOptionValueSerializer(
            many=True,
            read_only=True,
        )
    )

    class Meta:

        model = ProductVariant

        fields = [
            "id",
            "option_values",
            "sku",
            "price",
            "stock",
            "is_active",
        ]


# =========================================================
# Product Review
# =========================================================


class ProductReviewSerializer(
    serializers.ModelSerializer,
):

    user = serializers.StringRelatedField(
        read_only=True,
    )

    class Meta:

        model = ProductReview

        fields = [
            "id",
            "user",
            "rating",
            "comment",
            "is_approved",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "user",
            "is_approved",
            "created_at",
            "updated_at",
        ]

    def validate_rating(
        self,
        value,
    ):

        if value < 1 or value > 5:

            raise serializers.ValidationError(
                "امتیاز باید بین ۱ تا ۵ باشد."
            )

        return value

    def validate(
        self,
        attrs,
    ):

        request = self.context.get(
            "request"
        )

        product = self.context.get(
            "product"
        )

        if (
            request
            and request.user.is_authenticated
            and product
        ):

            exists = ProductReview.objects.filter(
                product=product,
                user=request.user,
            ).exists()

            if exists:

                raise serializers.ValidationError(
                    {
                        "detail": (
                            "شما قبلاً برای این محصول "
                            "نظر ثبت کرده‌اید."
                        )
                    }
                )

        return attrs

# =========================================================
# Product Question Reply
# =========================================================


class ProductQuestionReplySerializer(
    serializers.ModelSerializer,
):

    sender = serializers.StringRelatedField(
        read_only=True,
    )

    class Meta:

        model = ProductQuestionReply

        fields = [
            "id",
            "sender",
            "content",
            "created_at",
        ]

        read_only_fields = [
            "id",
            "sender",
            "created_at",
        ]


# =========================================================
# Product Question List
# =========================================================

class ProductQuestionListSerializer(
    serializers.ModelSerializer,
):

    user = serializers.StringRelatedField(
        read_only=True,
    )

    replies_count = serializers.IntegerField(
        read_only=True,
    )

    class Meta:

        model = ProductQuestion

        fields = [
            "id",
            "user",
            "content",
            "status",
            "replies_count",
            "created_at",
        ]

        read_only_fields = [
            "id",
            "user",
            "status",
            "replies_count",
            "created_at",
        ]


# =========================================================
# Product Question Create
# =========================================================

class ProductQuestionCreateSerializer(
    serializers.ModelSerializer,
):

    class Meta:

        model = ProductQuestion

        fields = [
            "content",
        ]


# =========================================================
# Product Question Reply Create
# =========================================================

class ProductQuestionReplyCreateSerializer(
    serializers.ModelSerializer,
):

    class Meta:

        model = ProductQuestionReply

        fields = [
            "content",
        ]
