from django.shortcuts import get_object_or_404, render
from rest_framework.generics import ListCreateAPIView, RetrieveAPIView, CreateAPIView
from rest_framework.exceptions import ValidationError
from . import serializers
from .models import ContactMessage, Ticket, TicketStatus
from django.contrib.auth import get_user_model
from rest_framework.permissions import IsAuthenticated
from . import custom_permissions

User = get_user_model()


class ContactMessageListCreateAPIView(ListCreateAPIView):

    permission_classes = [
        IsAuthenticated,
        custom_permissions.IsNormalUser,
    ]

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
        serializer.save(
            user=self.request.user
        )


class TicketListCreateAPIView(ListCreateAPIView):

    permission_classes = [
        IsAuthenticated,
        custom_permissions.IsNormalUser,
    ]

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
        serializer.save(
            user=self.request.user
        )


class TicketDetailAPIView(RetrieveAPIView):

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


class TicketReplyCreateAPIView(CreateAPIView):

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
            raise ValidationError(".این تیکت بسته شده است")

        ticket.wait_for_admin()

        serializer.save(
            sender=self.request.user,
            ticket=ticket,
        )
