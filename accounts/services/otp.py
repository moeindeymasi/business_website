import hashlib

import hmac

import secrets

from datetime import (
    timedelta,
)

from django.conf import (
    settings,
)

from django.core.cache import (
    cache,
)

from django.utils import (
    timezone,
)

from .. import (
    custom_exceptions,
)


OTP_KEY_PREFIX = "auth:phone_otp"

OTP_COOLDOWN_PREFIX = (
    "auth:phone_otp_cooldown"
)


# =========================================================
# Phone OTP Service
# =========================================================

class PhoneOTPService:

    # =====================================================
    # Phone
    # =====================================================

    @staticmethod
    def _normalize_phone(
        phone,
    ):

        return phone.strip()

    # =====================================================
    # Redis Keys
    # =====================================================

    @classmethod
    def _otp_key(
        cls,
        phone,
    ):

        phone = cls._normalize_phone(
            phone
        )

        return (
            f"{OTP_KEY_PREFIX}:{phone}"
        )

    @classmethod
    def _cooldown_key(
        cls,
        phone,
    ):

        phone = cls._normalize_phone(
            phone
        )

        return (
            f"{OTP_COOLDOWN_PREFIX}:{phone}"
        )

    # =====================================================
    # Hash
    # =====================================================

    @staticmethod
    def _hash_code(
        code,
    ):

        secret = (
            settings.SECRET_KEY.encode()
        )

        return hmac.new(
            secret,
            code.encode(),
            hashlib.sha256,
        ).hexdigest()

    # =====================================================
    # Generate
    # =====================================================

    @staticmethod
    def generate_code():

        return "".join(
            secrets.choice(
                "0123456789"
            )
            for _ in range(
                settings.PHONE_OTP_LENGTH
            )
        )

    # =====================================================
    # Create + Send
    # =====================================================

    @classmethod
    def create_and_send(
        cls,
        phone,
    ):

        # =====================================================
        # OTP Verification Disabled
        # =====================================================

        if not settings.PHONE_OTP_VERIFICATION:

            raise (
                custom_exceptions.PhoneOTPDisabledException()
            )

        # =====================================================
        # Normalize Phone
        # =====================================================

        phone = (
            cls._normalize_phone(
                phone,
            )
        )

        cooldown_key = (
            cls._cooldown_key(
                phone,
            )
        )

        # -------------------------------------------------
        # Cooldown
        # -------------------------------------------------

        if not cache.add(
            cooldown_key,
            True,
            timeout=(
                settings
                .PHONE_OTP_RESEND_COOLDOWN_SECONDS
            ),
        ):

            return {
                "success": False,
                "error": (
                    "لطفاً قبل از ارسال مجدد "
                    "کمی صبر کنید."
                ),
            }

        # -------------------------------------------------
        # Generate OTP
        # -------------------------------------------------

        code = cls.generate_code()

        expires_at = (
            timezone.now()
            + timedelta(
                seconds=(
                    settings
                    .PHONE_OTP_EXPIRE_SECONDS
                )
            )
        )

        data = {
            "code_hash": cls._hash_code(
                code
            ),
            "attempts": 0,
            "expires_at": (
                expires_at.timestamp()
            ),
        }

        # -------------------------------------------------
        # Save OTP in Redis
        # -------------------------------------------------

        cache.set(
            cls._otp_key(phone),
            data,
            timeout=(
                settings
                .PHONE_OTP_EXPIRE_SECONDS
            ),
        )

        # -------------------------------------------------
        # Send SMS
        # -------------------------------------------------

        result = OtpSmsService.send_otp(
            phone=phone,
            code=code,
        )

        # -------------------------------------------------
        # SMS Failed
        # -------------------------------------------------

        if not result["success"]:

            cache.delete(
                cls._otp_key(phone)
            )

            cache.delete(
                cooldown_key
            )

            return {
                "success": False,
                "error": result["error"],
            }

        # -------------------------------------------------
        # Success
        # -------------------------------------------------

        return {
            "success": True,
            "message": (
                "کد تایید با موفقیت ارسال شد."
            ),
            "expires_in": (
                settings.PHONE_OTP_EXPIRE_SECONDS
            ),
        }

    # =====================================================
    # Verify
    # =====================================================

    @classmethod
    def verify(
        cls,
        phone,
        code,
    ):

        phone = cls._normalize_phone(
            phone
        )

        code = code.strip()

        key = cls._otp_key(
            phone
        )

        data = cache.get(
            key
        )

        # -------------------------------------------------
        # OTP Not Found
        # -------------------------------------------------

        if not data:

            return (
                False,
                "کد تایید وجود ندارد یا منقضی شده است.",
            )

        # -------------------------------------------------
        # Expiration
        # -------------------------------------------------

        expires_at = data.get(
            "expires_at"
        )

        if (
            not expires_at
            or timezone.now().timestamp()
            >= expires_at
        ):

            cache.delete(
                key
            )

            return (
                False,
                "کد تایید منقضی شده است.",
            )

        # -------------------------------------------------
        # Attempts
        # -------------------------------------------------

        attempts = data.get(
            "attempts",
            0,
        )

        if (
            attempts
            >= settings.PHONE_OTP_MAX_ATTEMPTS
        ):

            cache.delete(
                key
            )

            return (
                False,
                "تعداد تلاش‌های مجاز برای این کد تمام شده است.",
            )

        # -------------------------------------------------
        # Compare Hash
        # -------------------------------------------------

        expected_hash = data[
            "code_hash"
        ]

        actual_hash = cls._hash_code(
            code
        )

        if not hmac.compare_digest(
            expected_hash,
            actual_hash,
        ):

            data["attempts"] = (
                attempts + 1
            )

            # زمان باقی‌مانده OTP

            remaining_seconds = int(
                expires_at
                - timezone.now().timestamp()
            )

            if remaining_seconds <= 0:

                cache.delete(
                    key
                )

                return (
                    False,
                    "کد تایید منقضی شده است.",
                )

            cache.set(
                key,
                data,
                timeout=remaining_seconds,
            )

            remaining_attempts = (
                settings.PHONE_OTP_MAX_ATTEMPTS
                - data["attempts"]
            )

            return (
                False,
                (
                    "کد تایید اشتباه است. "
                    f"{remaining_attempts} "
                    "تلاش دیگر باقی مانده است."
                ),
            )

        # -------------------------------------------------
        # OTP Correct
        # -------------------------------------------------

        cache.delete(
            key
        )

        cache.delete(
            cls._cooldown_key(phone)
        )

        return True, None


# =========================================================
# OTP SMS Service
# =========================================================

class OtpSmsService:

    @staticmethod
    def send_otp(
        phone,
        code,
    ):

        from accounts.sms_otp import (
            send_otp_sms
        )

        return send_otp_sms(
            phone=phone,
            code=code,
        )
