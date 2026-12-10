"""Iteración 0 — Un solo comando por entorno.

Regla del proyecto (Eliab, 10-dic-2026):
- Aquí (Oria Machine) todo corre en dev, sin Docker, con UN comando: `npm run dev`
  desde la raíz → levanta backend (Django, SQLite) y frontend (Vite) juntos.
- En otro entorno con Docker: `docker compose up --build` (o `docker-compose up --build`)
  levanta frontend, backend y base de datos de una vez, SIN pasos previos obligatorios.

PROPUESTA (no está en docs/requirements): valores por defecto SOLO de desarrollo en el
Compose para que arranque sin .env; en producción se definen en .env (RNF-08).
"""
import json
import os
import re
import stat

import yaml

COMPOSE = "docker-compose.yml"


def _compose(repo_root):
    return yaml.safe_load((repo_root / COMPOSE).read_text())


# ---------- Modo dev (sin Docker) ----------

def test_package_json_raiz_expone_run_dev(repo_root):
    pkg = json.loads((repo_root / "package.json").read_text())
    scripts = pkg["scripts"]
    for nombre in ["dev", "setup", "test"]:
        assert nombre in scripts, f"falta `npm run {nombre}` en la raíz"
    assert "scripts/dev.sh" in scripts["dev"]


def test_dev_sh_existe_y_es_ejecutable(repo_root):
    script = repo_root / "scripts" / "dev.sh"
    assert script.exists()
    assert os.stat(script).st_mode & stat.S_IXUSR


def test_dev_sh_levanta_backend_y_frontend(repo_root):
    texto = (repo_root / "scripts" / "dev.sh").read_text()
    assert "dev-backend.sh" in texto and "dev-frontend.sh" in texto
    assert "dev-setup.sh" in texto, "si falta el entorno, dev.sh debe prepararlo solo"
    assert "trap" in texto, "al cortar (Ctrl+C) debe apagar ambos procesos"


# ---------- Docker Compose (otro entorno) ----------

def test_un_solo_archivo_compose_compatible_con_ambos_comandos(repo_root):
    """docker-compose.yml lo leen `docker compose` (v2) y `docker-compose` (v1)."""
    assert (repo_root / COMPOSE).exists()
    assert not (repo_root / "compose.yaml").exists(), "dos archivos Compose crean ambigüedad"


def test_compose_levanta_front_back_y_db(repo_root):
    services = _compose(repo_root)["services"]
    for nombre in ["frontend", "api", "db"]:
        assert nombre in services, nombre
    assert "5173:5173" in services["frontend"]["ports"]
    assert "8000:8000" in services["api"]["ports"]


def test_compose_no_exige_env_para_arrancar(repo_root):
    """`docker compose up` debe funcionar sin crear .env primero.

    Sin `env_file`: Compose lee .env solo (si existe) para interpolar ${VAR:-defecto};
    así funciona igual con `docker compose` (v2) y `docker-compose` (v1).
    """
    services = _compose(repo_root)["services"]
    for nombre, svc in services.items():
        assert "env_file" not in svc, f"{nombre}: env_file obliga a tener .env"


def test_compose_variables_de_bd_con_valor_por_defecto(repo_root):
    services = _compose(repo_root)["services"]
    con_default = re.compile(r"^\$\{[A-Z_]+:-[^}]+\}$")
    for var in ["POSTGRES_DB", "POSTGRES_USER", "POSTGRES_PASSWORD"]:
        assert con_default.match(str(services["db"]["environment"][var])), f"db.{var}"
        for nombre in ["api", "worker", "beat"]:
            assert con_default.match(str(services[nombre]["environment"][var])), f"{nombre}.{var}"


def test_compose_api_aplica_migraciones_al_arrancar(repo_root):
    cmd = _compose(repo_root)["services"]["api"]["command"]
    assert "migrate" in cmd
