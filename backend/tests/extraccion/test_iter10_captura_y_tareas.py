"""Iteración 10 — Captura única (demo), tareas programadas APAGADAS y observabilidad
(docs/tdd/04 §2–3; D-01 = captura única para la demo)."""
import datetime as dt
import json
import logging
from decimal import Decimal
from pathlib import Path
from unittest import mock

import pytest
import yaml
from django.core.management import call_command
from django.test import override_settings

from apps.comparison.models import ProductMatch
from apps.extraction import tasks
from apps.extraction.listing import NormalizedListing
from apps.extraction.models import ExtractionRun
from apps.extraction.observability import redact
from apps.extraction.runner import run_stores
from apps.offers.models import Offer
from apps.price_history.models import PriceRecord
from config.celery import app as celery_app, build_beat_schedule
from tests.dominio.fixtures import producto, tienda

CUANDO = dt.datetime(2026, 12, 1, 12, 0, tzinfo=dt.timezone.utc)
FIX = Path(__file__).parent / "fixtures"


def listado(store, url, price="799.00"):
    return NormalizedListing(store=store.name, url=url, title="Teléfono X 128 GB Negro",
                             price=Decimal(price), currency="USD", checked_at=CUANDO)


# ---------- Tareas programadas: el código existe pero está APAGADO ----------

def test_programacion_apagada_por_defecto():
    from django.conf import settings
    assert settings.EXTRACTION_SCHEDULE_ENABLED is False
    assert build_beat_schedule() == {}
    assert not celery_app.conf.beat_schedule


@override_settings(EXTRACTION_SCHEDULE_ENABLED=True, EXTRACTION_SCHEDULE_HOURS=6)
def test_T_JOB_001_002_si_se_activa_la_tarea_se_registra_con_frecuencia_de_configuracion():
    plan = build_beat_schedule()
    entrada = plan["actualizar-precios"]
    assert entrada["task"] == "apps.extraction.tasks.refresh_all_stores"
    assert entrada["schedule"] == dt.timedelta(hours=6)


@pytest.mark.django_db
def test_T_JOB_004_007_una_subtarea_por_tienda_activa_y_permitida():
    A, B = tienda("Tienda A"), tienda("Tienda B")
    tienda("Tienda C", is_active=False)
    tienda("Tienda E", extraction_allowed=False)
    with mock.patch.object(tasks.refresh_store, "delay") as delay:
        tasks.refresh_all_stores()
    assert sorted(c.args[0] for c in delay.call_args_list) == sorted([A.id, B.id])


@pytest.mark.django_db
def test_T_JOB_006_no_dos_ejecuciones_simultaneas_de_la_misma_tienda():
    A = tienda("Tienda A")
    with tasks.store_lock(A.id) as primero:
        assert primero is True
        with tasks.store_lock(A.id) as segundo:
            assert segundo is False


def test_T_JOB_008_subtarea_con_tiempo_maximo():
    assert tasks.refresh_store.soft_time_limit and tasks.refresh_store.soft_time_limit > 0


def test_compose_worker_y_beat_en_perfil_opcional(repo_root):
    """`docker compose up` levanta solo frontend, API y BD; lo programado va aparte."""
    services = yaml.safe_load((repo_root / "docker-compose.yml").read_text())["services"]
    for nombre in ["worker", "beat"]:
        assert services[nombre].get("profiles") == ["programado"], nombre
    for nombre in ["api", "frontend", "db"]:
        assert "profiles" not in services[nombre], nombre


# ---------- Observabilidad ----------

@pytest.mark.django_db
def test_T_OBS_001_error_de_extractor_registrado_con_contexto(caplog):
    A = tienda("Tienda A")
    caplog.set_level(logging.ERROR, logger="dealmatch.extraction")

    def falla(store):
        raise ConnectionError("tiempo de espera agotado")

    run_stores([A], collect=falla)
    rec = [r for r in caplog.records if r.name == "dealmatch.extraction"][0]
    assert rec.module_name == "extraction" and rec.operation == "collect" and rec.store == "Tienda A"
    assert rec.error_type == "ConnectionError" and "tiempo de espera" in rec.getMessage()
    assert rec.created


@pytest.mark.django_db
def test_T_OBS_002_registro_de_ejecucion_con_conteos():
    A = tienda("Tienda A")
    run = run_stores([A], collect=lambda s: [listado(s, f"{s.base_url}/p/1")])[0]
    run.refresh_from_db()
    assert run.started_at and run.finished_at and run.finished_at >= run.started_at
    assert run.status == "ok"
    assert (run.processed, run.created, run.updated, run.invalid, run.errors) == (1, 1, 0, 0, 0)


def test_T_OBS_003_registros_enmascaran_credenciales():
    texto = "fallo token=abc123 Authorization: Bearer xyz.987 cookie=sessionid=s3cr3t password=hunter2"
    limpio = redact(texto)
    for secreto in ["abc123", "xyz.987", "s3cr3t", "hunter2"]:
        assert secreto not in limpio
    assert "***" in limpio


@pytest.mark.django_db
def test_T_OBS_004_advertencias_separadas_de_errores():
    A = tienda("Tienda A")
    from apps.extraction.base import ExtractionResult
    res = ExtractionResult(listings=[listado(A, f"{A.base_url}/p/1")], warnings=["listado sin precio: x"])
    run = run_stores([A], collect=lambda s: res)[0]
    assert run.warnings == ["listado sin precio: x"] and run.error_detail == []
    assert run.invalid == 1 and run.errors == 0 and run.status == "ok"


# ---------- Captura única: comando, exportación y carga de la instantánea ----------

@pytest.mark.django_db
def test_comando_captura_una_vez_desde_dataset(tmp_path):
    cfg = tmp_path / "captura.json"
    cfg.write_text(json.dumps({"user_agent": "DealMatchBot/0.1 (+demo)", "sources": [
        {"type": "dataset", "path": str(FIX / "dataset.csv"),
         "stores": {"Tienda C": {"base_url": "https://tiendac.example"}}}]}))
    call_command("capturar", config=str(cfg))
    o = Offer.objects.get()
    assert (o.store.name, o.current_price, o.source) == ("Tienda C", Decimal("749.00"), "dataset")
    assert ExtractionRun.objects.get().status == "ok"


@pytest.mark.django_db
def test_comando_captura_respeta_tienda_no_permitida(tmp_path):
    cfg = tmp_path / "captura.json"
    cfg.write_text(json.dumps({"user_agent": "DealMatchBot/0.1", "sources": [
        {"type": "web", "store": {"name": "Tienda E", "base_url": "https://tiendae.example",
                                  "extraction_allowed": False},
         "urls": ["https://tiendae.example/telefonos"]}]}))
    with mock.patch("apps.extraction.collect.urllib_transport", side_effect=AssertionError("sin red")):
        call_command("capturar", config=str(cfg))
    assert ExtractionRun.objects.get().status == "skipped_policy"


def test_config_de_captura_de_ejemplo_es_valida(repo_root):
    ejemplo = json.loads((repo_root / "backend" / "capture" / "captura.example.json").read_text())
    assert ejemplo["user_agent"] and ejemplo["sources"]


@pytest.mark.django_db
def test_exportar_y_cargar_instantanea_reproduce_los_datos(tmp_path):
    A = tienda("Tienda A")
    p = producto("Teléfono X", variant_attributes={"capacidad": "128 GB", "color": "Negro"})
    run_stores([A], collect=lambda s: [listado(s, f"{s.base_url}/p/1")])
    destino = tmp_path / "snapshot.json"
    call_command("exportar_captura", output=str(destino))
    datos = json.loads(destino.read_text())
    modelos = {d["model"] for d in datos}
    assert {"stores.store", "catalog.product", "offers.offer", "comparison.productmatch",
            "price_history.pricerecord"} <= modelos
    assert not any(m.startswith(("auth.", "sessions.", "admin.")) for m in modelos)

    Offer.objects.all().delete() if False else None
    from django.core.management import call_command as cc
    cc("flush", "--noinput")
    call_command("cargar_captura", input=str(destino))
    call_command("cargar_captura", input=str(destino))  # idempotente
    assert Offer.objects.count() == 1 and PriceRecord.objects.count() == 1
    assert ProductMatch.objects.get().product.name == p.name


@pytest.mark.django_db
def test_cargar_captura_sin_archivo_no_falla(tmp_path, capsys):
    call_command("cargar_captura", input=str(tmp_path / "no-existe.json"))
    assert "no hay captura" in capsys.readouterr().out.lower()


def test_setup_dev_carga_la_captura(repo_root):
    assert "cargar_captura" in (repo_root / "scripts" / "dev-setup.sh").read_text()
    api = yaml.safe_load((repo_root / "docker-compose.yml").read_text())["services"]["api"]["command"]
    assert "cargar_captura" in api
