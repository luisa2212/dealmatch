"""Tareas programadas de actualización (T-JOB-001…008).
APAGADAS para la demo (D-01): nadie las llama y beat no las registra salvo que se active
EXTRACTION_SCHEDULE_ENABLED. Se conservan, con sus pruebas, para el día que se quieran usar."""
import contextlib
import json
from pathlib import Path

from celery import shared_task
from django.conf import settings
from django.core.cache import cache

from apps.stores.models import Store

LOCK_SECONDS = 60 * 60


@contextlib.contextmanager
def store_lock(store_id):
    """Evita dos ejecuciones simultáneas de la misma tienda (T-JOB-006)."""
    clave = f"extraction-lock-{store_id}"
    obtenido = cache.add(clave, "1", LOCK_SECONDS)
    try:
        yield obtenido
    finally:
        if obtenido:
            cache.delete(clave)


@shared_task
def refresh_all_stores():
    """Una subtarea por tienda activa y permitida (T-JOB-004, T-JOB-007)."""
    for store_id in Store.objects.filter(is_active=True, extraction_allowed=True).values_list("id", flat=True):
        refresh_store.delay(store_id)


@shared_task(soft_time_limit=15 * 60, time_limit=16 * 60)
def refresh_store(store_id):
    """Vuelve a consultar las fuentes web de esta tienda según el plan de captura configurado."""
    from apps.extraction.collect import web_collector
    from apps.extraction.runner import run_stores

    store = Store.objects.get(pk=store_id)
    plan_path = Path(getattr(settings, "CAPTURE_PLAN_PATH", "") or "")
    if not plan_path.is_file():
        return "sin plan de captura configurado"
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    fuentes = [s for s in plan.get("sources", [])
               if s.get("type") in ("web", "shopify") and s["store"]["name"] == store.name]
    with store_lock(store_id) as libre:
        if not libre:
            return "ya hay una ejecución en curso"
        for fuente in fuentes:
            run_stores([store], web_collector(fuente, plan.get("user_agent") or settings.EXTRACTION_USER_AGENT),
                       source=fuente["type"])
    return "ok"
