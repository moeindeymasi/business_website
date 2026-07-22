from django.urls import path
from . import views

urlpatterns = [
    # دیدن پروفایل خود و ویرایش اطلاعات
    path(
        "profile/",
        views.ProfileRetrieveUpdateAPIView.as_view(),
        name="profile-retrieve-update",
    ),
]
