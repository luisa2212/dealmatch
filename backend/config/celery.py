"""Celery: worker y beat comparten el código del backend (SYSTEM_ARCHITECTURE §1).

D-01 = CAPTURA ÚNICA para la demo: la tarea periódica existe pero NO se registra salvo que
EXTRACTION_SCHEDULE_ENABLED=true. En Docker Compose, worker y beat están en el perfil
opcional "programado" (docker compose --profile programado up)."""
import datetime as dt
import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")
app = Celery("dealmatch")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()


def build_beat_schedule() -> dict:
    from django.conf import settings
    if not getattr(settings, "EXTRACTION_SCHEDULE_ENABLED", False):
        return {}
    return {"actualizar-precios": {
        "task": "apps.extraction.tasks.refresh_all_stores",
        "schedule": dt.timedelta(hours=settings.EXTRACTION_SCHEDULE_HOURS)}}


@app.on_after_finalize.connect
def _registrar_programacion(sender, **kwargs):
    sender.conf.beat_schedule = build_beat_schedule()
