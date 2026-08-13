from django.shortcuts import (
    get_object_or_404,
)

from django.contrib.auth import (
    get_user_model,
)

from rest_framework.exceptions import (
    ValidationError,
)

from rest_framework.generics import (
    CreateAPIView,
    ListCreateAPIView,
    RetrieveAPIView,
)

from rest_framework.permissions import (
    IsAuthenticated,
)

from common.mixins.responses import (
    BaseResponseMixin,
)

from common.pagination import (
    DefaultCursorPagination,
    DefaultNumberPagination,
)

from common.utils.logger import (
    log_communication,
)

from . import (
    custom_permissions,
    serializers,
)

from .models import (
    ContactMessage,
    Ticket,
    TicketStatus,
)


User = get_user_model()


# =========================================================
# Contact Message
# =========================================================

class ContactMessageListCreateAPIView(
    BaseResponseMixin,
    ListCreateAPIView,
):

    success_details = {
        "GET": (
            ".پیام های کاربران با موفقیت دریافت شدند"
        ),
        "POST": (
            ".پیام کاربر با موفقیت ایجاد شد"
        ),
    }

    permission_classes = [
        IsAuthenticated,
        custom_permissions.IsNormalUser,
    ]

    pagination_class = (
        DefaultCursorPagination
    )

    # =====================================================
    # Queryset
    # =====================================================

    def get_queryset(self):

        return (
            ContactMessage.objects
            .filter(
                user=self.request.user,
            )
            .order_by(
                "-created_date",
            )
        )

    # =====================================================
    # Serializer
    # =====================================================

    def get_serializer_class(self):

        if self.request.method == "GET":

            return (
                serializers.ContactMessageListSerializer
            )

        return (
            serializers.ContactMessageCreateSerializer
        )

    # =====================================================
    # Create
    # =====================================================

    def perform_create(
        self,
        serializer,
    ):

        contact = serializer.save(
            user=self.request.user,
        )

        log_communication(
            event="CONTACT_MESSAGE_CREATED",
            request=self.request,
            user=self.request.user,
            contact_message_id=contact.id,
            subject=contact.subject,
        )


# =========================================================
# Ticket List / Create
# =========================================================

class TicketListCreateAPIView(
    BaseResponseMixin,
    ListCreateAPIView,
):

    success_details = {
        "GET": (
            ".تیکت‌ها با موفقیت دریافت شدند"
        ),
        "POST": (
            ".تیکت با موفقیت ایجاد شد"
        ),
    }

    permission_classes = [
        IsAuthenticated,
        custom_permissions.IsNormalUser,
    ]

    pagination_class = (
        DefaultCursorPagination
    )

    # =====================================================
    # Queryset
    # =====================================================

    def get_queryset(self):

        return (
            Ticket.objects
            .filter(
                user=self.request.user,
            )
            .order_by(
                "-created_date",
            )
        )

    # =====================================================
    # Serializer
    # =====================================================

    def get_serializer_class(self):

        if self.request.method == "GET":

            return (
                serializers.TicketListSerializer
            )

        return (
            serializers.TicketCreateSerializer
        )

    # =====================================================
    # Create
    # =====================================================

    def perform_create(
        self,
        serializer,
    ):

        ticket = serializer.save(
            user=self.request.user,
        )

        log_communication(
            event="TICKET_CREATED",
            request=self.request,
            user=self.request.user,
            ticket_id=ticket.id,
            subject=ticket.subject,
            status=ticket.status,
        )


# =========================================================
# Ticket Detail
# =========================================================

class TicketDetailAPIView(
    BaseResponseMixin,
    RetrieveAPIView,
):

    success_detail = (
        ".تیکت با موفقیت دریافت شد"
    )

    serializer_class = (
        serializers.TicketDetailSerializer
    )

    permission_classes = [
        IsAuthenticated,
        custom_permissions.IsNormalUser,
    ]

    def get_queryset(self):

        return (
            Ticket.objects
            .filter(
                user=self.request.user,
            )
            .prefetch_related(
                "replies",
            )
        )


# =========================================================
# Ticket Reply Create
# =========================================================

class TicketReplyCreateAPIView(
    BaseResponseMixin,
    CreateAPIView,
):

    success_detail = (
        ".تیکت پاسخ با موفقیت ایجاد شد"
    )

    serializer_class = (
        serializers.TicketReplyCreateSerializer
    )

    permission_classes = [
        IsAuthenticated,
        custom_permissions.IsNormalUser,
    ]

    # =====================================================
    # Create
    # =====================================================

    def perform_create(
        self,
        serializer,
    ):

        ticket = get_object_or_404(
            Ticket,
            pk=self.kwargs["pk"],
            user=self.request.user,
        )

        # -------------------------------------------------
        # Closed Ticket
        # -------------------------------------------------

        if ticket.status == TicketStatus.CLOSED:

            log_communication(
                event="TICKET_REPLY_FAILED",
                request=self.request,
                user=self.request.user,
                ticket_id=ticket.id,
                reason="Ticket is closed",
                level="warning",
            )

            raise ValidationError(
                ".این تیکت بسته شده است"
            )

        # -------------------------------------------------
        # Change Status
        # -------------------------------------------------

        ticket.wait_for_admin()

        # -------------------------------------------------
        # Create Reply
        # -------------------------------------------------

        reply = serializer.save(
            sender=self.request.user,
            ticket=ticket,
        )

        log_communication(
            event="TICKET_REPLY_CREATED",
            request=self.request,
            user=self.request.user,
            ticket_id=ticket.id,
            reply_id=reply.id,
        )
