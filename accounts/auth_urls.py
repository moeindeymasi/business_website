from django.urls import path
from . import views

urlpatterns = [

    path(
        "login/",
        views.CustomLoginView.as_view(),
        name="login",
    ),

    path(
        "logout/",
        views.CustomLogoutView.as_view(),
        name="logout",
    ),

    path(
        "password/change/",
        views.CustomPasswordChangeView.as_view(),
        name="password-change",
    ),

    path(
        "registration/send-otp/",
        views.SendPhoneOTPView.as_view(),
        name="registration-send-otp",
    ),

    path(
        "registration/",
        views.CustomRegisterView.as_view(),
        name="registration",
    ),

    path(
        "token/refresh/",
        views.CustomTokenRefreshView.as_view(),
        name="token-refresh",
    ),

    path(
        "token/verify/",
        views.CustomTokenVerifyView.as_view(),
        name="token-verify",
    ),

    # path(
    #     "user/",
    #     views.CustomUserDetailsView.as_view(),
    #     name="user-detail",
    # ),
]
