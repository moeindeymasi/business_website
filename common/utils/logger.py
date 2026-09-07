import logging
import json
import traceback
from uuid import uuid4

auth_logger = logging.getLogger("auth")
security_logger = logging.getLogger("security")
payment_logger = logging.getLogger("payment")
shop_logger = logging.getLogger("shop")
api_logger = logging.getLogger("api")
celery_logger = logging.getLogger("project.celery")
admin_logger = logging.getLogger("admin")
blog_logger = logging.getLogger("blog")
products_logger = logging.getLogger("products")
services_logger = logging.getLogger("services")
communication_logger = logging.getLogger("communication")
cms_logger = logging.getLogger("cms")
gallery_logger = logging.getLogger("gallery")
discounts_logger = logging.getLogger("discounts")
cart_logger = logging.getLogger("cart")
orders_logger = logging.getLogger("orders")


def get_client_ip(request):
    """
    گرفتن IP واقعی کاربر
    """

    x_forwarded_for = request.META.get(
        "HTTP_X_FORWARDED_FOR"
    )

    if x_forwarded_for:
        return x_forwarded_for.split(",")[0].strip()

    return request.META.get(
        "REMOTE_ADDR"
    )


def get_user_info(user):
    """
    اطلاعات کاربر برای لاگ
    """

    if user and user.is_authenticated:
        return {
            "id": user.id,
            "username": user.username,
            "email": user.email,
        }

    return {
        "id": None,
        "username": "Anonymous",
        "email": "Anonymous",
    }


def build_log_context(
    request=None,
    user=None,
    task=None,
):
    """
        اطلاعات مشترک تمام لاگ‌ها
    """

    context = {}

    if request:

        context.update({

            "ip": get_client_ip(request),

            "path": request.path,

            "method": request.method,

            "user_agent": request.META.get(
                "HTTP_USER_AGENT",
                "-"
            ),

        })

    if user:
        context["user"] = get_user_info(user)

    if task:
        context["task"] = task

    return context


SENSITIVE_FIELDS = {
    "password",
    "password1",
    "password2",
    "old_password",
    "new_password",
    "confirm_password",

    "token",
    "refresh",
    "access",

    "secret",
    "api_key",

    "authorization",
    "client_secret",
    "private_key",
}


def sanitize(data):

    if isinstance(data, dict):

        result = {}

        for key, value in data.items():

            if str(key).lower() in SENSITIVE_FIELDS:
                result[key] = "***"

            else:
                result[key] = sanitize(value)

        return result

    if isinstance(data, list):
        return [sanitize(i) for i in data]

    return data


def format_details(data: dict) -> str:

    return json.dumps(
        sanitize(data),
        indent=4,
        ensure_ascii=False,
        default=str,
    )


def write_log(
    logger,
    event,
    request=None,
    user=None,
    task=None,
    status=None,
    duration=None,
    exception=None,
    correlation_id=None,
    level="info",
    **extra
):
    """
    تابع اصلی ثبت لاگ
    """

    context = build_log_context(
        request=request,
        user=user,
        task=task,
    )

    context.update(extra)

    if status is not None:
        context["status"] = status

    if duration is not None:
        context["duration"] = duration

    if exception:
        context["exception"] = str(exception)
        context["traceback"] = traceback.format_exc()

    if correlation_id:
        context["correlation_id"] = correlation_id

    elif request and hasattr(request, "correlation_id"):
        context["correlation_id"] = request.correlation_id

    else:
        context["correlation_id"] = str(uuid4())

    message = f"""
EVENT:
{event}

DETAILS:
{format_details(context)}
"""

    getattr(logger, level)(message)


def log_auth(event, **kwargs):
    write_log(
        logger=auth_logger,
        event=event,
        **kwargs
    )


def log_security(event, **kwargs):
    write_log(
        logger=security_logger,
        event=event,
        **kwargs
    )


def log_payment(event, **kwargs):
    write_log(
        logger=payment_logger,
        event=event,
        **kwargs
    )


def log_shop(event, **kwargs):
    write_log(
        logger=shop_logger,
        event=event,
        **kwargs
    )


def log_api(event, **kwargs):
    write_log(
        logger=api_logger,
        event=event,
        **kwargs
    )


def log_celery(event, **kwargs):
    write_log(
        logger=celery_logger,
        event=event,
        **kwargs
    )


def log_admin(event, **kwargs):
    write_log(
        logger=admin_logger,
        event=event,
        **kwargs
    )


def log_blog(event, **kwargs):
    write_log(
        logger=blog_logger,
        event=event,
        **kwargs,
    )


def log_products(event, **kwargs):
    write_log(
        logger=products_logger,
        event=event,
        **kwargs,
    )


def log_services(event, **kwargs):
    write_log(
        logger=services_logger,
        event=event,
        **kwargs,
    )


def log_communication(event, **kwargs):
    write_log(
        logger=communication_logger,
        event=event,
        **kwargs,
    )


def log_cms(event, **kwargs):
    write_log(
        logger=cms_logger,
        event=event,
        **kwargs,
    )


def log_gallery(event, **kwargs):
    write_log(
        logger=gallery_logger,
        event=event,
        **kwargs,
    )


def log_discount(event, **kwargs):
    write_log(
        logger=discounts_logger,
        event=event,
        **kwargs,
    )


def log_cart(event, **kwargs):
    write_log(
        logger=cart_logger,
        event=event,
        **kwargs,
    )


def log_orders(event, **kwargs):
    write_log(
        logger=orders_logger,
        event=event,
        **kwargs,
    )
