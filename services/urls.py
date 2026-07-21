from django.urls import path
from . import views

urlpatterns = [
    path(
        "",
        views.ServiceListAPIView.as_view(),
        name="service-list",
    ),
    path(
        "<str:slug>/",
        views.ServiceDetailAPIView.as_view(),
        name="service-detail",
    ),
]
