from django.urls import path
from . import views

urlpatterns = [
    # دیدن پروفایل خود و ویرایش اطلاعات
    path(
        "profile/",
        views.ProfileRetrieveUpdateAPIView.as_view(),
        name="profile-retrieve-update",
    ),
    # درخواست ریست کردن رمز عبور با فرستادن کد تایید
    path(
        "password/reset/",
        views.PasswordResetRequestView.as_view(),
        name="password-reset",
    ),
    # تایید کد تایید و دادن رمز جدید
    path(
        "password/reset/confirm/",
        views.PasswordResetConfirmView.as_view(),
        name="password-reset-confirm",
    ),
]
