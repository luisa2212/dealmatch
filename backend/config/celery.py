"""Celery: worker y beat comparten el código del backend (SYSTEM_ARCHITECTURE §1)."""
import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")
app = Celery("dealmatch")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
