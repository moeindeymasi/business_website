from ..models import (
    ProductOption,
    ProductOptionValue,
)

from rest_framework import (
    serializers,
)

# =========================================================
# Option Value
# =========================================================


class ProductOptionValueSerializer(
    serializers.ModelSerializer,
):

    class Meta:

        model = ProductOptionValue

        fields = [
            "id",
            "value",
        ]


# =========================================================
# Option
# =========================================================

class ProductOptionSerializer(
    serializers.ModelSerializer,
):

    values = ProductOptionValueSerializer(
        many=True,
        read_only=True,
    )

    class Meta:

        model = ProductOption

        fields = [
            "id",
            "name",
            "values",
        ]
