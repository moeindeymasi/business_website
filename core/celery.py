import os
from celery import app as celery_app

# ست کردن تنظیمات پیش‌فرض جنگو برای سلری
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')

app = celery_app.Celery('core')

# خواندن تمام تنظیماتی که با پیشوند CELERY_ در settings.py تعریف شده‌اند
app.config_from_object('django.conf:settings', namespace='CELERY')

# لود کردن خودکار tasks.py از تمام اپلیکیشن‌ها (مثل notifications)
app.autodiscover_tasks()
