from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.exceptions import AuthenticationFailed
from dj_rest_auth.serializers import LoginSerializer
from rest_framework import serializers
from dj_rest_auth.registration.serializers import RegisterSerializer
from .models import User, Profile


class CustomRegisterSerializer(RegisterSerializer):
    username = None


class CustomLoginSerializer(LoginSerializer):

    username = None
    email = serializers.EmailField(required=True)


class UserSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "is_staff",
            "is_superuser",
        )


class ProfileDetailSerializer(serializers.ModelSerializer):

    user = UserSerializer(read_only=True)

    class Meta:
        model = Profile
        fields = (
            "user",
            "first_name",
            "last_name",
            "image",
            "description",
            "created_date",
            "updated_date",
        )


class ProfileUpdateSerializer(serializers.ModelSerializer):

    class Meta:
        model = Profile
        fields = (
            "first_name",
            "last_name",
            "image",
            "description",
        )


class CustomTokenRefreshSerializer(TokenRefreshSerializer):

    def validate(self, attrs):

        refresh = self.token_class(
            attrs["refresh"]
        )

        user_id = refresh.get("user_id")

        try:
            user = User.objects.get(
                pk=user_id
            )
        except User.DoesNotExist:
            raise AuthenticationFailed(
                "کاربر مربوط به این توکن پیدا نشد."
            )

        if not user.is_active:
            raise AuthenticationFailed(
                "حساب کاربری شما غیرفعال است."
            )

        return super().validate(attrs)
