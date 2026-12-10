"""Iteración 0 — Seguridad y configuración. docs/tdd/07 §2 (T-NFR-002…005)."""
import os
import subprocess
import sys

import pytest


def test_T_NFR_002_gitignore_excluye_env_y_credenciales(repo_root):
    for ruta in [".env", ".env.local", "backend/.env", "secrets/x.json", "clave.pem"]:
        r = subprocess.run(["git", "check-ignore", "-q", ruta], cwd=repo_root)
        assert r.returncode == 0, f"'{ruta}' no está ignorado por git"
    r = subprocess.run(["git", "check-ignore", "-q", ".env.example"], cwd=repo_root)
    assert r.returncode != 0, ".env.example NO debe ignorarse"


def _env_example(repo_root):
    pares = {}
    for linea in (repo_root / ".env.example").read_text().splitlines():
        linea = linea.strip()
        if linea and not linea.startswith("#"):
            k, _, v = linea.partition("=")
            pares[k.strip()] = v.strip()
    return pares


def test_T_NFR_003_env_example_lista_todas_las_variables(repo_root):
    from config.env import REQUIRED_ENV_VARS
    ejemplo = _env_example(repo_root)
    faltan = [v for v in REQUIRED_ENV_VARS if v not in ejemplo]
    assert faltan == [], f".env.example no declara: {faltan}"


def test_T_NFR_003_env_example_sin_valores_reales(repo_root):
    con_valor = {k: v for k, v in _env_example(repo_root).items() if v}
    assert con_valor == {}, f".env.example tiene valores: {list(con_valor)}"


def test_T_NFR_004_variable_obligatoria_faltante_falla_temprano(monkeypatch):
    from django.core.exceptions import ImproperlyConfigured
    from config.env import require_env
    monkeypatch.delenv("DJANGO_SECRET_KEY", raising=False)
    with pytest.raises(ImproperlyConfigured, match="DJANGO_SECRET_KEY"):
        require_env("DJANGO_SECRET_KEY")


def test_T_NFR_004_mensaje_no_imprime_valores_sensibles(monkeypatch):
    from django.core.exceptions import ImproperlyConfigured
    from config.env import require_env
    secreto = "valor-super-secreto-123"
    monkeypatch.setenv("POSTGRES_PASSWORD", secreto)
    monkeypatch.delenv("DJANGO_SECRET_KEY", raising=False)
    with pytest.raises(ImproperlyConfigured) as exc:
        require_env("DJANGO_SECRET_KEY")
    assert secreto not in str(exc.value)


def test_T_NFR_005_produccion_con_debug_desactivado(backend_root):
    env = {k: v for k, v in os.environ.items() if not k.startswith(("DJANGO_", "POSTGRES_"))}
    env.update({
        "DJANGO_SETTINGS_MODULE": "config.settings.prod",
        "DJANGO_SECRET_KEY": "x" * 50, "DJANGO_ALLOWED_HOSTS": "dealmatch.example",
        "DJANGO_DEBUG": "true",  # aunque se intente activar, prod lo ignora
        "POSTGRES_DB": "d", "POSTGRES_USER": "u", "POSTGRES_PASSWORD": "p",
        "POSTGRES_HOST": "h", "POSTGRES_PORT": "5432", "REDIS_URL": "redis://r:6379/0",
    })
    r = subprocess.run([sys.executable, "-c",
                        "import django;django.setup();from django.conf import settings;print(settings.DEBUG)"],
                       cwd=backend_root, env=env, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert r.stdout.strip() == "False"


def test_T_NFR_004_prod_sin_secret_key_no_arranca(backend_root):
    env = {k: v for k, v in os.environ.items() if not k.startswith(("DJANGO_", "POSTGRES_"))}
    env["DJANGO_SETTINGS_MODULE"] = "config.settings.prod"
    r = subprocess.run([sys.executable, "-c", "import django;django.setup()"],
                       cwd=backend_root, env=env, capture_output=True, text=True)
    assert r.returncode != 0
    assert "DJANGO_SECRET_KEY" in r.stderr
