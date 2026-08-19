from django.db import (
    transaction,
)

from rest_framework import (
    serializers,
)

from rest_framework_simplejwt.exceptions import (
    AuthenticationFailed,
)

from rest_framework_simplejwt.serializers import (
    TokenRefreshSerializer,
)

from dj_rest_auth.serializers import (
    LoginSerializer,
)

from dj_rest_auth.registration.serializers import (
    RegisterSerializer,
)

from .models import (
    Profile,
    User,
    phone_regex,
)

from discounts.models.referral import (
    ReferralUsage,
)


# =========================================================
# Register
# =========================================================

class CustomRegisterSerializer(
    RegisterSerializer,
):

    username = serializers.CharField(
        max_length=150,
        required=True,
    )

    email = serializers.EmailField(
        required=False,
        allow_blank=True,
        allow_null=True,
    )

    phonenumber = serializers.CharField(
        max_length=11,
        validators=[
            phone_regex,
        ],
    )

    otp_code = serializers.CharField(
        max_length=6,
        min_length=6,
        required=True,
        write_only=True,
    )

    referral_code = serializers.CharField(
        max_length=10,
        required=False,
        allow_blank=True,
        write_only=True,
    )

    # =====================================================
    # Validate Username
    # =====================================================

    def validate_username(
        self,
        value,
    ):

        value = value.strip()

        if User.objects.filter(
            username=value
        ).exists():

            raise serializers.ValidationError(
                "این نام کاربری قبلاً ثبت شده است."
            )

        return value

    # =====================================================
    # Validate Phone
    # =====================================================

    def validate_phonenumber(
        self,
        value,
    ):

        value = value.strip()

        if User.objects.filter(
            phonenumber=value
        ).exists():

            raise serializers.ValidationError(
                "این شماره تلفن قبلاً ثبت شده است."
            )

        return value

    # =====================================================
    # Validate OTP
    # =====================================================

    def validate_otp_code(
        self,
        value,
    ):

        value = value.strip()

        if not value.isdigit():

            raise serializers.ValidationError(
                "کد تایید باید فقط شامل اعداد باشد."
            )

        return value

    # =====================================================
    # Validate Referral
    # =====================================================

    def validate_referral_code(
        self,
        value,
    ):

        value = value.strip().upper()

        if not value:

            return ""

        if not User.objects.filter(
            referral_code=value
        ).exists():

            raise serializers.ValidationError(
                "کد معرف معتبر نیست."
            )

        return value

    # =====================================================
    # Clean Data
    # =====================================================

    def get_cleaned_data(
        self,
    ):

        data = super().get_cleaned_data()

        data["username"] = (
            self.validated_data["username"]
        )

        data["phonenumber"] = (
            self.validated_data["phonenumber"]
        )

        data["email"] = (
            self.validated_data.get(
                "email"
            )
        )

        return data

    # =====================================================
    # Save
    # =====================================================

    @transaction.atomic
    def save(
        self,
        request,
    ):

        referral_code = (
            self.validated_data.get(
                "referral_code"
            )
        )

        user = super().save(
            request
        )

        user.phonenumber = (
            self.validated_data[
                "phonenumber"
            ]
        )

        user.is_phone_verified = True

        user.email = (
            self.validated_data.get(
                "email"
            )
        )

        user.save(
            update_fields=[
                "phonenumber",
                "is_phone_verified",
                "email",
            ]
        )

        if referral_code:

            referrer = User.objects.get(
                referral_code=referral_code
            )

            ReferralUsage.objects.create(
                referrer=referrer,
                referred_user=user,
            )

        return user


# =========================================================
# Send Phone OTP
# =========================================================

class SendPhoneOTPSerializer(
    serializers.Serializer,
):

    phonenumber = serializers.CharField(
        max_length=11,
        validators=[
            phone_regex,
        ],
    )

    # =====================================================
    # Validation
    # =====================================================

    def validate_phonenumber(
        self,
        value,
    ):

        value = value.strip()

        if User.objects.filter(
            phonenumber=value
        ).exists():

            raise serializers.ValidationError(
                "این شماره تلفن قبلاً ثبت شده است."
            )

        return value


# =========================================================
# Login
# =========================================================

class CustomLoginSerializer(
    LoginSerializer,
):

    username = serializers.CharField(
        required=True,
    )

    password = serializers.CharField(
        required=True,
        write_only=True,
    )


# =========================================================
# User
# =========================================================

class UserSerializer(
    serializers.ModelSerializer,
):

    class Meta:
        model = User

        fields = (
            "id",
            "username",
            "is_staff",
            "is_superuser",
        )


# =========================================================
# Profile Detail
# =========================================================

class ProfileDetailSerializer(
    serializers.ModelSerializer,
):

    user = UserSerializer(
        read_only=True,
    )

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


# =========================================================
# Profile Update
# =========================================================

class ProfileUpdateSerializer(
    serializers.ModelSerializer,
):

    class Meta:
        model = Profile

        fields = (
            "first_name",
            "last_name",
            "image",
            "description",
        )


# =========================================================
# Token Refresh
# =========================================================

class CustomTokenRefreshSerializer(
    TokenRefreshSerializer,
):

    # =====================================================
    # Validation
    # =====================================================

    def validate(
        self,
        attrs,
    ):

        refresh = self.token_class(
            attrs["refresh"]
        )

        user_id = refresh.get(
            "user_id"
        )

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

        return super().validate(
            attrs
        )
