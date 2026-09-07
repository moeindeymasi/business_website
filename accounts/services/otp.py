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

from common.utils.logger import (
    log_auth,
)

from .. import (
    custom_exceptions,
)


OTP_KEY_PREFIX = "auth:phone_otp"

OTP_COOLDOWN_PREFIX = (
    "auth:phone_otp_cooldown"
)


# =========================================================
# Phone Mask
# =========================================================

def mask_phone(
    phone,
):

    phone = str(
        phone
    )

    if len(
        phone
    ) < 7:

        return phone

    return (
        f"{phone[:4]}"
        f"*****"
        f"{phone[-2:]}"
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

        phone = (
            cls._normalize_phone(
                phone
            )
        )

        return (
            f"{OTP_KEY_PREFIX}:{phone}"
        )

    @classmethod
    def _cooldown_key(
        cls,
        phone,
    ):

        phone = (
            cls._normalize_phone(
                phone
            )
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

        # =================================================
        # OTP Verification Disabled
        # =================================================

        if not settings.PHONE_OTP_VERIFICATION:

            log_auth(
                event="PHONE_OTP_SEND_REJECTED",
                level="warning",
                phone=mask_phone(
                    phone
                ),
                reason="OTP_VERIFICATION_DISABLED",
            )

            raise (
                custom_exceptions
                .PhoneOTPDisabledException()
            )

        # =================================================
        # Normalize Phone
        # =================================================

        phone = (
            cls._normalize_phone(
                phone,
            )
        )

        masked_phone = (
            mask_phone(
                phone
            )
        )

        log_auth(
            event="PHONE_OTP_SEND_REQUESTED",
            phone=masked_phone,
        )

        cooldown_key = (
            cls._cooldown_key(
                phone,
            )
        )

        # =================================================
        # Cooldown
        # =================================================

        if not cache.add(
            cooldown_key,
            True,
            timeout=(
                settings
                .PHONE_OTP_RESEND_COOLDOWN_SECONDS
            ),
        ):

            log_auth(
                event="PHONE_OTP_SEND_COOLDOWN",
                level="warning",
                phone=masked_phone,
                cooldown_seconds=(
                    settings
                    .PHONE_OTP_RESEND_COOLDOWN_SECONDS
                ),
            )

            return {
                "success": False,
                "error": (
                    "لطفاً قبل از ارسال مجدد "
                    "کمی صبر کنید."
                ),
            }

        # =================================================
        # Generate OTP
        # =================================================

        code = (
            cls.generate_code()
        )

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
            "code_hash": (
                cls._hash_code(
                    code
                )
            ),
            "attempts": 0,
            "expires_at": (
                expires_at.timestamp()
            ),
        }

        # =================================================
        # Save OTP in Cache
        # =================================================

        cache.set(
            cls._otp_key(
                phone
            ),
            data,
            timeout=(
                settings
                .PHONE_OTP_EXPIRE_SECONDS
            ),
        )

        log_auth(
            event="PHONE_OTP_CREATED",
            phone=masked_phone,
            expires_in=(
                settings
                .PHONE_OTP_EXPIRE_SECONDS
            ),
        )

        # =================================================
        # Send SMS
        # =================================================

        try:

            result = (
                OtpSmsService
                .send_otp(
                    phone=phone,
                    code=code,
                )
            )

        except Exception as exc:

            cache.delete(
                cls._otp_key(
                    phone
                )
            )

            cache.delete(
                cooldown_key
            )

            log_auth(
                event="PHONE_OTP_SEND_EXCEPTION",
                level="error",
                exception=exc,
                phone=masked_phone,
            )

            return {
                "success": False,
                "error": (
                    "خطایی در ارسال کد تایید رخ داد."
                ),
            }

        # =================================================
        # SMS Failed
        # =================================================

        if not result[
            "success"
        ]:

            cache.delete(
                cls._otp_key(
                    phone
                )
            )

            cache.delete(
                cooldown_key
            )

            log_auth(
                event="PHONE_OTP_SEND_FAILED",
                level="warning",
                phone=masked_phone,
                error=result.get(
                    "error"
                ),
            )

            return {
                "success": False,
                "error": result[
                    "error"
                ],
            }

        # =================================================
        # Success
        # =================================================

        log_auth(
            event="PHONE_OTP_SENT",
            phone=masked_phone,
            provider_message_id=(
                result.get(
                    "provider_message_id"
                )
            ),
            expires_in=(
                settings
                .PHONE_OTP_EXPIRE_SECONDS
            ),
        )

        return {
            "success": True,
            "message": (
                "کد تایید با موفقیت ارسال شد."
            ),
            "expires_in": (
                settings
                .PHONE_OTP_EXPIRE_SECONDS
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

        phone = (
            cls._normalize_phone(
                phone
            )
        )

        code = (
            code.strip()
        )

        masked_phone = (
            mask_phone(
                phone
            )
        )

        log_auth(
            event="PHONE_OTP_VERIFY_REQUESTED",
            phone=masked_phone,
        )

        key = (
            cls._otp_key(
                phone
            )
        )

        data = (
            cache.get(
                key
            )
        )

        # =================================================
        # OTP Not Found
        # =================================================

        if not data:

            log_auth(
                event="PHONE_OTP_NOT_FOUND",
                level="warning",
                phone=masked_phone,
            )

            return (
                False,
                "کد تایید وجود ندارد یا منقضی شده است.",
            )

        # =================================================
        # Expiration
        # =================================================

        expires_at = (
            data.get(
                "expires_at"
            )
        )

        if (
            not expires_at
            or timezone.now().timestamp()
            >= expires_at
        ):

            cache.delete(
                key
            )

            log_auth(
                event="PHONE_OTP_EXPIRED",
                level="warning",
                phone=masked_phone,
            )

            return (
                False,
                "کد تایید منقضی شده است.",
            )

        # =================================================
        # Attempts
        # =================================================

        attempts = (
            data.get(
                "attempts",
                0,
            )
        )

        if (
            attempts
            >= settings.PHONE_OTP_MAX_ATTEMPTS
        ):

            cache.delete(
                key
            )

            log_auth(
                event="PHONE_OTP_MAX_ATTEMPTS_REACHED",
                level="warning",
                phone=masked_phone,
                attempts=attempts,
            )

            return (
                False,
                "تعداد تلاش‌های مجاز برای این کد تمام شده است.",
            )

        # =================================================
        # Compare Hash
        # =================================================

        expected_hash = (
            data[
                "code_hash"
            ]
        )

        actual_hash = (
            cls._hash_code(
                code
            )
        )

        # =================================================
        # Invalid OTP
        # =================================================

        if not hmac.compare_digest(
            expected_hash,
            actual_hash,
        ):

            data[
                "attempts"
            ] = (
                attempts + 1
            )

            remaining_seconds = int(
                expires_at
                - timezone.now().timestamp()
            )

            if remaining_seconds <= 0:

                cache.delete(
                    key
                )

                log_auth(
                    event="PHONE_OTP_EXPIRED",
                    level="warning",
                    phone=masked_phone,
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
                settings
                .PHONE_OTP_MAX_ATTEMPTS
                - data[
                    "attempts"
                ]
            )

            log_auth(
                event="PHONE_OTP_VERIFY_FAILED",
                level="warning",
                phone=masked_phone,
                attempts=data[
                    "attempts"
                ],
                remaining_attempts=(
                    remaining_attempts
                ),
            )

            return (
                False,
                (
                    "کد تایید اشتباه است. "
                    f"{remaining_attempts} "
                    "تلاش دیگر باقی مانده است."
                ),
            )

        # =================================================
        # OTP Correct
        # =================================================

        cache.delete(
            key
        )

        cache.delete(
            cls._cooldown_key(
                phone
            )
        )

        log_auth(
            event="PHONE_OTP_VERIFIED",
            phone=masked_phone,
            attempts=attempts,
        )

        return (
            True,
            None,
        )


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
