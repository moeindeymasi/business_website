from django.urls import (
    path,
)

from . import (
    views,
)

urlpatterns = [
    # دیدن لیست پیام های ارتباط و ایجاد آن ها
    path('contact-messages/',
         views.ContactMessageListCreateAPIView.as_view(),
         name='contact-message-list-create'),
    # دیدن لیست تیکت ها و ایجاد آن ها
    path(
        "tickets/",
        views.TicketListCreateAPIView.as_view(),
        name="ticket-list-create",
    ),
    # دیدن جزییات تیکت و تیکت های پاسخ آن
    path(
        "tickets/<int:pk>/",
        views.TicketDetailAPIView.as_view(),
        name="ticket-detail",
    ),
    # ایجاد تیکت پاسخ
    path(
        "tickets/<int:pk>/replies/",
        views.TicketReplyCreateAPIView.as_view(),
        name="ticket-reply-create",
    )
]
