from django.shortcuts import get_object_or_404, render
from rest_framework.generics import ListCreateAPIView, RetrieveAPIView, CreateAPIView
from rest_framework.exceptions import ValidationError
from . import serializers
from .models import ContactMessage, Ticket, TicketStatus
from django.contrib.auth import get_user_model
from rest_framework.permissions import IsAuthenticated
from . import custom_permissions
from common.utils.logger import log_communication
from common.pagination import DefaultNumberPagination, DefaultCursorPagination
from common.mixins import BaseResponseMixin

User = get_user_model()


class ContactMessageListCreateAPIView(BaseResponseMixin, ListCreateAPIView):

    success_details = {
        "GET": ".پیام های کاربران با موفقیت دریافت شدند",
        "POST": ".پیام کاربر با موفقیت ایجاد شد",
    }

    permission_classes = [
        IsAuthenticated,
        custom_permissions.IsNormalUser,
    ]

    pagination_class = DefaultCursorPagination

    def get_queryset(self):

        user = self.request.user

        return ContactMessage.objects.filter(
            user=user
        ).order_by('-created_date')

    def get_serializer_class(self):
        if self.request.method == "GET":
            return serializers.ContactMessageListSerializer
        return serializers.ContactMessageCreateSerializer

    def perform_create(self, serializer):
        contact = serializer.save(
            user=self.request.user
        )

        log_communication(
            event="CONTACT_MESSAGE_CREATED",
            request=self.request,
            user=self.request.user,
            contact_message_id=contact.id,
            subject=contact.subject,
        )


class TicketListCreateAPIView(BaseResponseMixin, ListCreateAPIView):

    success_details = {
        "GET": ".تیکت‌ها با موفقیت دریافت شدند",
        "POST": ".تیکت با موفقیت ایجاد شد",
    }

    permission_classes = [
        IsAuthenticated,
        custom_permissions.IsNormalUser,
    ]

    pagination_class = DefaultCursorPagination

    def get_queryset(self):

        user = self.request.user

        return Ticket.objects.filter(
            user=user
        ).order_by(
            '-created_date',
        )

    def get_serializer_class(self):
        if self.request.method == "GET":
            return serializers.TicketListSerializer
        return serializers.TicketCreateSerializer

    def perform_create(self, serializer):
        ticket = serializer.save(
            user=self.request.user
        )

        log_communication(
            event="TICKET_CREATED",
            request=self.request,
            user=self.request.user,
            ticket_id=ticket.id,
            subject=ticket.subject,
            status=ticket.status,
        )


class TicketDetailAPIView(BaseResponseMixin, RetrieveAPIView):

    success_detail = ".تیکت با موفقیت دریافت شد"

    serializer_class = serializers.TicketDetailSerializer
    permission_classes = [
        IsAuthenticated,
        custom_permissions.IsNormalUser,
    ]

    def get_queryset(self):
        return Ticket.objects.filter(
            user=self.request.user
        ).prefetch_related(
            "replies"
        )


class TicketReplyCreateAPIView(BaseResponseMixin, CreateAPIView):

    success_detail = ".تیکت پاسخ با موفقیت ایجاد شد"

    serializer_class = serializers.TicketReplyCreateSerializer
    permission_classes = [
        IsAuthenticated,
        custom_permissions.IsNormalUser,
    ]

    def perform_create(self, serializer):
        ticket = get_object_or_404(
            Ticket,
            pk=self.kwargs["pk"],
            user=self.request.user,
        )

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

        ticket.wait_for_admin()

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
