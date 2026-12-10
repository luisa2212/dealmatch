"""Iteración 0 — Entorno de desarrollo SIN Docker (Oria Machine / máquina del desarrollador).

Regla del proyecto: aquí todo se desarrolla en modo dev, sin Docker.
Docker Compose queda preparado para ejecutarse en otro entorno (T-ARQ-006/007).

PROPUESTA (no está en docs/requirements): settings `config.settings.local`
= dev sin contenedores → SQLite en archivo + Celery en modo eager, sin Redis ni PostgreSQL.
Las pruebas que necesitan PostgreSQL real (p. ej. T-NFR-020) se ejecutan con Compose o en CI.
"""
import os
import stat
import subprocess
import sys

import yaml

SNIPPET = (
    "import django;django.setup();from django.conf import settings as s;"
    "print(s.DEBUG);print(s.DATABASES['default']['ENGINE']);"
    "print(s.DATABASES['default']['NAME']);print(s.CELERY_TASK_ALWAYS_EAGER)"
)


def _env_sin_servicios(**extra):
    """Entorno limpio: sin variables de Django, PostgreSQL ni Redis."""
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("DJANGO_", "POSTGRES_", "REDIS_"))}
    env.update(extra)
    return env


def test_local_arranca_sin_postgres_ni_redis(backend_root):
    r = subprocess.run([sys.executable, "-c", SNIPPET], cwd=backend_root,
                       env=_env_sin_servicios(DJANGO_SETTINGS_MODULE="config.settings.local"),
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    debug, engine, nombre, eager = r.stdout.split()
    assert debug == "True"
    assert engine == "django.db.backends.sqlite3"
    assert nombre.endswith("db.sqlite3"), "la BD local debe ser un archivo (persiste entre reinicios del servidor)"
    assert eager == "True", "sin Redis, las tareas Celery se ejecutan en el mismo proceso"


def test_manage_py_usa_local_por_defecto(backend_root):
    """`python manage.py runserver` sin variables debe funcionar en la máquina de desarrollo."""
    r = subprocess.run([sys.executable, "manage.py", "check"], cwd=backend_root,
                       env=_env_sin_servicios(), capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def test_local_bd_sqlite_ignorada_por_git(repo_root):
    r = subprocess.run(["git", "check-ignore", "-q", "backend/db.sqlite3"], cwd=repo_root)
    assert r.returncode == 0, "backend/db.sqlite3 no debe subirse al repositorio"


def test_compose_sigue_usando_postgres_y_settings_dev(repo_root):
    """Compose NO usa los settings locales: en contenedores manda PostgreSQL + Redis."""
    services = yaml.safe_load((repo_root / "docker-compose.yml").read_text())["services"]
    for nombre in ["api", "worker", "beat"]:
        env = services[nombre].get("environment", {})
        assert env.get("DJANGO_SETTINGS_MODULE") == "config.settings.dev", nombre
        assert env.get("POSTGRES_HOST") == "db", nombre


def test_compose_espera_bd_y_redis_sanos(repo_root):
    """Para ejecutarlo en otro entorno sin carreras de arranque."""
    services = yaml.safe_load((repo_root / "docker-compose.yml").read_text())["services"]
    assert "healthcheck" in services["db"]
    assert "healthcheck" in services["redis"]
    for nombre in ["api", "worker", "beat"]:
        deps = services[nombre]["depends_on"]
        assert deps["db"]["condition"] == "service_healthy", nombre
        assert deps["redis"]["condition"] == "service_healthy", nombre


def test_compose_frontend_apunta_al_api_del_compose(repo_root):
    services = yaml.safe_load((repo_root / "docker-compose.yml").read_text())["services"]
    env = services["frontend"].get("environment", {})
    assert env.get("VITE_API_PROXY") == "http://api:8000"


def test_scripts_de_desarrollo_existen_y_son_ejecutables(repo_root):
    for script in ["dev-setup.sh", "dev-backend.sh", "dev-frontend.sh"]:
        ruta = repo_root / "scripts" / script
        assert ruta.exists(), f"falta scripts/{script}"
        assert ruta.stat().st_mode & stat.S_IXUSR, f"scripts/{script} no es ejecutable"


def test_scripts_dev_no_dependen_de_docker(repo_root):
    for script in ["dev-setup.sh", "dev-backend.sh", "dev-frontend.sh"]:
        texto = (repo_root / "scripts" / script).read_text()
        assert "docker" not in texto.lower(), f"scripts/{script} no debe usar Docker"
