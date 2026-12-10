"""Iteración 0 — Esqueleto. Tests de docs/tdd/07 §1 (T-ARQ)."""
import importlib

import pytest
import yaml

APPS = ["catalog", "stores", "offers", "comparison", "price_history", "extraction"]


def test_T_ARQ_001_repo_unico_con_estructura_base(repo_root):
    esperados = ["frontend", "backend", "docs", "docker", "scripts",
                 ".env.example", ".gitignore", "docker-compose.yml", "README.md"]
    faltan = [e for e in esperados if not (repo_root / e).exists()]
    assert faltan == [], f"Faltan en la raíz: {faltan}"


@pytest.mark.parametrize("app", APPS)
def test_T_ARQ_002_modulos_backend_son_apps_django(app):
    mod = importlib.import_module(f"apps.{app}.apps")
    config = [v for v in vars(mod).values()
              if isinstance(v, type) and getattr(v, "name", None) == f"apps.{app}"]
    assert config, f"apps.{app} no define un AppConfig con name='apps.{app}'"


@pytest.mark.parametrize("app", APPS)
def test_T_ARQ_002_modulos_registrados_en_settings(settings, app):
    assert f"apps.{app}" in settings.INSTALLED_APPS


def _compose(repo_root):
    return yaml.safe_load((repo_root / "docker-compose.yml").read_text())["services"]


def test_T_ARQ_006_compose_define_servicios_requeridos(repo_root):
    services = _compose(repo_root)
    for nombre in ["api", "worker", "beat", "db", "redis"]:
        assert nombre in services, f"compose.yaml sin servicio '{nombre}'"
    assert "postgres" in services["db"]["image"]
    assert "redis" in services["redis"]["image"]


def test_T_ARQ_006_api_worker_beat_comparten_imagen_backend(repo_root):
    services = _compose(repo_root)
    imagenes = {services[s].get("image") for s in ["api", "worker", "beat"]}
    assert len(imagenes) == 1 and None not in imagenes, \
        "api, worker y beat deben usar la misma imagen de backend"
