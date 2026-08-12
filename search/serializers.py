from rest_framework import serializers


# =========================================================
# Search Query
# =========================================================

class SearchQuerySerializer(
    serializers.Serializer,
):

    q = serializers.CharField(
        required=False,
    )

    type = serializers.ChoiceField(
        choices=[
            "product",
            "service",
            "post",
        ],
        required=False,
    )

    ordering = serializers.ChoiceField(
        choices=[
            "newest",
            "oldest",
        ],
        required=False,
    )
