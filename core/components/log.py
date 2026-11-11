from logging.handlers import TimedRotatingFileHandler
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent

LOG_DIR = BASE_DIR / "logs"

LOG_DIR.mkdir(
    parents=True,
    exist_ok=True
)

for folder in [
    "django",
    "auth",
    "security",
    "payment",
    "celery",
    "api",
    "admin",

    "blog",
    "products",
    "services",
    "communication",
    "cms",
    "gallery",
    "discounts",
    "cart",
    "orders",
]:
    (LOG_DIR / folder).mkdir(
        parents=True,
        exist_ok=True,
    )

LOG_ROTATE_WHEN = "midnight"
LOG_BACKUP_COUNT = 30

# old handler => 'class': 'logging.handlers.TimedRotatingFileHandler'

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'standard': {
            'format':
            '{levelname} | {asctime} | {name} | {message}',
            'style': '{',
        },

        'detailed': {
            'format':
            '{levelname} | {asctime} | {name} | {module}:{lineno} | {message}',
            'style': '{',
        },
    },
    'handlers': {
        'django_error': {
            'class': 'concurrent_log_handler.ConcurrentTimedRotatingFileHandler',
            'filename': LOG_DIR / 'django/error.log',
            'formatter': 'detailed',
            'level': 'ERROR',
            'encoding': 'utf-8',

            'when': 'midnight',
            'interval': 1,
            'backupCount': 30,
        },

        'auth_file': {
            'class': 'concurrent_log_handler.ConcurrentTimedRotatingFileHandler',
            'filename': LOG_DIR / 'auth/auth.log',
            'formatter': 'detailed',
            'level': 'INFO',
            'encoding': 'utf-8',

            'when': 'midnight',
            'interval': 1,
            'backupCount': 30,

            'utc': False,
        },

        'security_file': {
            'class': 'concurrent_log_handler.ConcurrentTimedRotatingFileHandler',
            'filename': LOG_DIR / 'security/security.log',
            'formatter': 'detailed',
            'level': 'WARNING',
            'encoding': 'utf-8',

            'when': 'midnight',
            'interval': 1,
            'backupCount': 180,

            'utc': False,
        },

        'payment_file': {
            'class': 'concurrent_log_handler.ConcurrentTimedRotatingFileHandler',
            'filename': LOG_DIR / 'payment/payment.log',
            'formatter': 'detailed',
            'level': 'INFO',
            'encoding': 'utf-8',

            'when': 'midnight',
            'interval': 1,
            'backupCount': 90,

            'utc': False,
        },

        'celery_file': {
            'class': 'concurrent_log_handler.ConcurrentTimedRotatingFileHandler',
            'filename': LOG_DIR / 'celery/celery.log',
            'formatter': 'detailed',
            'level': 'INFO',
            'encoding': 'utf-8',

            'when': 'midnight',
            'backupCount': 30,
        },

        'api_file': {
            'class': 'concurrent_log_handler.ConcurrentTimedRotatingFileHandler',
            'filename': LOG_DIR / 'api/api.log',
            'formatter': 'detailed',
            'level': 'INFO',
            'encoding': 'utf-8',

            'when': 'midnight',
            'interval': 1,
            'backupCount': 30,
        },

        'admin_file': {
            'class': 'concurrent_log_handler.ConcurrentTimedRotatingFileHandler',
            'filename': LOG_DIR / 'admin/admin.log',
            'formatter': 'detailed',
            'level': 'INFO',
            'encoding': 'utf-8',

            'when': 'midnight',
            'interval': 1,
            'backupCount': 30,
        },

        'blog_file': {
            'class': 'concurrent_log_handler.ConcurrentTimedRotatingFileHandler',
            'filename': LOG_DIR / 'blog/blog.log',
            'formatter': 'detailed',
            'level': 'INFO',
            'encoding': 'utf-8',

            'when': 'midnight',
            'interval': 1,
            'backupCount': 30,
        },

        'products_file': {
            'class': 'concurrent_log_handler.ConcurrentTimedRotatingFileHandler',
            'filename': LOG_DIR / 'products/products.log',
            'formatter': 'detailed',
            'level': 'INFO',
            'encoding': 'utf-8',

            'when': 'midnight',
            'interval': 1,
            'backupCount': 30,
        },

        'services_file': {
            'class': 'concurrent_log_handler.ConcurrentTimedRotatingFileHandler',
            'filename': LOG_DIR / 'services/services.log',
            'formatter': 'detailed',
            'level': 'INFO',
            'encoding': 'utf-8',

            'when': 'midnight',
            'interval': 1,
            'backupCount': 30,
        },

        'communication_file': {
            'class': 'concurrent_log_handler.ConcurrentTimedRotatingFileHandler',
            'filename': LOG_DIR / 'communication/communication.log',
            'formatter': 'detailed',
            'level': 'INFO',
            'encoding': 'utf-8',

            'when': 'midnight',
            'interval': 1,
            'backupCount': 30,
        },

        'cms_file': {
            'class': 'concurrent_log_handler.ConcurrentTimedRotatingFileHandler',
            'filename': LOG_DIR / 'cms/cms.log',
            'formatter': 'detailed',
            'level': 'INFO',
            'encoding': 'utf-8',

            'when': 'midnight',
            'interval': 1,
            'backupCount': 30,
        },

        'gallery_file': {
            'class': 'concurrent_log_handler.ConcurrentTimedRotatingFileHandler',
            'filename': LOG_DIR / 'gallery/gallery.log',
            'formatter': 'detailed',
            'level': 'INFO',
            'encoding': 'utf-8',

            'when': 'midnight',
            'interval': 1,
            'backupCount': 30,
        },

        'discounts_file': {
            'class': 'concurrent_log_handler.ConcurrentTimedRotatingFileHandler',
            'filename': LOG_DIR / 'discounts/discounts.log',
            'formatter': 'detailed',
            'level': 'INFO',
            'encoding': 'utf-8',

            'when': 'midnight',
            'interval': 1,
            'backupCount': 30,
        },

        'cart_file': {
            'class': 'concurrent_log_handler.ConcurrentTimedRotatingFileHandler',
            'filename': LOG_DIR / 'cart/cart.log',
            'formatter': 'detailed',
            'level': 'INFO',
            'encoding': 'utf-8',

            'when': 'midnight',
            'interval': 1,
            'backupCount': 30,
        },

        'orders_file': {
            'class': 'concurrent_log_handler.ConcurrentTimedRotatingFileHandler',
            'filename': LOG_DIR / 'orders/orders.log',
            'formatter': 'detailed',
            'level': 'INFO',
            'encoding': 'utf-8',

            'when': 'midnight',
            'interval': 1,
            'backupCount': 60,
        },
    },
    'loggers': {


        'django': {
            'handlers': [
                'django_error'
            ],
            'level': 'ERROR',
        },



        'auth': {
            'handlers': [
                'auth_file'
            ],
            'level': 'INFO',
            'propagate': False,
        },



        'security': {
            'handlers': [
                'security_file'
            ],
            'level': 'WARNING',
            'propagate': False,
        },



        'payment': {
            'handlers': [
                'payment_file'
            ],
            'level': 'INFO',
            'propagate': False,
        },



        'project.celery': {
            'handlers': [
                'celery_file'
            ],
            'level': 'INFO',
            'propagate': False,
        },



        'api': {
            'handlers': [
                'api_file'
            ],
            'level': 'INFO',
            'propagate': False,
        },



        'admin': {
            'handlers': [
                'admin_file'
            ],
            'level': 'INFO',
            'propagate': False,
        },



        'blog': {
            'handlers': [
                'blog_file',
            ],
            'level': 'INFO',
            'propagate': False,
        },



        'products': {
            'handlers': [
                'products_file',
            ],
            'level': 'INFO',
            'propagate': False,
        },



        'services': {
            'handlers': [
                'services_file',
            ],
            'level': 'INFO',
            'propagate': False,
        },



        'communication': {
            'handlers': [
                'communication_file',
            ],
            'level': 'INFO',
            'propagate': False,
        },



        'cms': {
            'handlers': [
                'cms_file',
            ],
            'level': 'INFO',
            'propagate': False,
        },



        'gallery': {
            'handlers': [
                'gallery_file',
            ],
            'level': 'INFO',
            'propagate': False,
        },



        'discounts': {
            'handlers': [
                'discounts_file',
            ],
            'level': 'INFO',
            'propagate': False,
        },



        'cart': {
            'handlers': [
                'cart_file',
            ],
            'level': 'INFO',
            'propagate': False,
        },



        'orders': {
            'handlers': [
                'orders_file'
            ],
            'level': 'INFO',
            'propagate': False,
        },
    }
}
