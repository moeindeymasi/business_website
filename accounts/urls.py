from django.urls import path
from . import views

urlpatterns = [
    path(
        "profile/",
        views.ProfileRetrieveUpdateAPIView.as_view(),
        name="profile-retrieve-update",
    ),
]
