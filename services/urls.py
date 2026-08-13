from django.urls import (
    path,
)

from . import (
    views,
)

urlpatterns = [
    # دیدن لیست سرویس ها
    path(
        "",
        views.ServiceListAPIView.as_view(),
        name="service-list",
    ),
    # دیدن جزییات سرویس
    path(
        "<str:slug>/",
        views.ServiceDetailAPIView.as_view(),
        name="service-detail",
    ),
]
