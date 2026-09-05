from django.db import (
    transaction,
)

from django.conf import (
    settings,
)

from rest_framework import (
    serializers,
)

from django.core.exceptions import (
    ValidationError,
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

from django.contrib.auth.password_validation import (
    validate_password,
)

from discounts.services.personal_discount import (
    PersonalDiscountService,
)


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
        required=settings.PHONE_OTP_VERIFICATION,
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

        # OTP disabled
        if not settings.PHONE_OTP_VERIFICATION:

            return value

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

            PersonalDiscountService.create_for_referrer(
                user=referrer,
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

    email = None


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
            "email",
            "phonenumber",
            "referral_code",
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
            "province",
            "city",
            "address",
            "postal_code",
            "birth_date",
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


# =========================================================
# Password Reset - Send OTP
# =========================================================

class PasswordResetRequestSerializer(
    serializers.Serializer,
):

    phonenumber = serializers.CharField(
        max_length=11,
        validators=[
            phone_regex,
        ],
    )

    def validate_phonenumber(
        self,
        value,
    ):

        value = value.strip()

        if not User.objects.filter(
            phonenumber=value,
        ).exists():

            raise serializers.ValidationError(
                "کاربری با این شماره تلفن پیدا نشد."
            )

        return value

# =========================================================
# Password Reset - Confirm
# =========================================================


class PasswordResetConfirmSerializer(
    serializers.Serializer,
):

    phonenumber = serializers.CharField(
        max_length=11,
        validators=[
            phone_regex,
        ],
    )

    otp_code = serializers.CharField(
        max_length=6,
        min_length=6,
        write_only=True,
    )

    new_password1 = serializers.CharField(
        write_only=True,
        style={
            "input_type": "password",
        },
    )

    new_password2 = serializers.CharField(
        write_only=True,
        style={
            "input_type": "password",
        },
    )

    # =====================================================
    # Validate Phone
    # =====================================================

    def validate_phonenumber(
        self,
        value,
    ):

        value = value.strip()

        if not User.objects.filter(
            phonenumber=value,
        ).exists():

            raise serializers.ValidationError(
                "کاربری با این شماره تلفن پیدا نشد."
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
    # Validate Password
    # =====================================================

    def validate(
        self,
        attrs,
    ):

        password1 = attrs[
            "new_password1"
        ]

        password2 = attrs[
            "new_password2"
        ]

        if password1 != password2:

            raise serializers.ValidationError(
                {
                    "new_password2":
                    "رمزهای عبور یکسان نیستند."
                }
            )

        user = User.objects.filter(
            phonenumber=attrs[
                "phonenumber"
            ],
        ).first()

        if user:

            try:

                validate_password(
                    password1,
                    user=user,
                )

            except ValidationError as exc:

                raise serializers.ValidationError(
                    {
                        "new_password1": list(
                            exc.messages
                        )
                    }
                )

        return attrs
