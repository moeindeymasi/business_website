from . import (
    serializers,
)

from .models import (
    ContactMessage,
    Ticket,
    TicketReply,
)

from rest_framework import (
    serializers,
)


# =========================================================
# Contact Message Create
# =========================================================

class ContactMessageCreateSerializer(
    serializers.ModelSerializer,
):

    class Meta:

        model = ContactMessage

        fields = (
            "subject",
            "content",
        )


# =========================================================
# Contact Message List
# =========================================================

class ContactMessageListSerializer(
    serializers.ModelSerializer,
):

    class Meta:

        model = ContactMessage

        fields = (
            "id",
            "subject",
            "content",
            "created_date",
        )


# =========================================================
# Ticket Create
# =========================================================

class TicketCreateSerializer(
    serializers.ModelSerializer,
):

    class Meta:

        model = Ticket

        fields = (
            "subject",
            "content",
            "attachment",
        )


# =========================================================
# Ticket List
# =========================================================

class TicketListSerializer(
    serializers.ModelSerializer,
):

    url = serializers.SerializerMethodField()

    class Meta:

        model = Ticket

        fields = (
            "id",
            "subject",
            "status",
            "created_date",
            "url",
        )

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
# Ticket Reply
# =========================================================

class TicketReplySerializer(
    serializers.ModelSerializer,
):

    class Meta:

        model = TicketReply

        fields = (
            "id",
            "content",
            "attachment",
            "created_date",
        )


# =========================================================
# Ticket Detail
# =========================================================

class TicketDetailSerializer(
    serializers.ModelSerializer,
):

    replies = TicketReplySerializer(
        many=True,
        read_only=True,
    )

    class Meta:

        model = Ticket

        fields = (
            "id",
            "subject",
            "content",
            "attachment",
            "status",
            "created_date",
            "replies",
        )


# =========================================================
# Ticket Reply Create
# =========================================================

class TicketReplyCreateSerializer(
    serializers.ModelSerializer,
):

    class Meta:

        model = TicketReply

        fields = (
            "content",
            "attachment",
        )
