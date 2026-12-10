# DealMatch

Comparador de precios entre tiendas: muestra el precio de cada oferta **con su fecha de consulta** y marca el **Mejor precio** solo entre ofertas comparables.

> Estado: **inicio del proyecto**. Este repositorio contiene por ahora la documentación base y la estructura de carpetas. Aún no hay código.

## Documentación

| Carpeta | Contenido |
|---|---|
| [`docs/requirements/`](docs/requirements/) | Documentos base del proyecto: requerimientos, arquitectura, flujos de usuario, especificación UI/UX y brief visual de la mascota. **Son la fuente de verdad.** |
| [`docs/tdd/`](docs/tdd/) | Especificación TDD (00–09): plan maestro, matriz de trazabilidad, casos de prueba por capa y decisiones pendientes. Guía el desarrollo. |
| [`docs/design/`](docs/design/) | `DESIGN.md`: sistema de diseño (tema "Madriguera"). |

Regla: si un caso de prueba o el diseño contradicen un documento de `docs/requirements/`, se corrige la prueba o el diseño, no el requerimiento.

## Estructura (según `SYSTEM_ARCHITECTURE.md` §5)

```text
dealmatch/
├── frontend/          Vue 3 + Vuetify 3
│   ├── src/{assets,components,layouts,views,router,services,stores}
│   └── tests/
├── backend/           Python + Django + Django REST Framework
│   ├── config/
│   ├── apps/{catalog,stores,offers,comparison,price_history,extraction,favorites_support}
│   ├── common/
│   └── tests/
├── docs/
├── docker/
├── scripts/
├── .env.example
└── .gitignore
```

`favorites_support` se mantiene solo si hace falta lógica compartida en backend; los favoritos del MVP viven en el frontend.

## Stack confirmado

Vue.js 3 · Vuetify 3 · Python + Django · Django REST Framework · PostgreSQL · Celery + Redis · Scrapy + BeautifulSoup · Playwright · Docker + Docker Compose · Git + GitHub.

## Configuración

Copiar `.env.example` a `.env` y completar los valores. `.env` nunca se sube al repositorio.

## Entorno de desarrollo (sin Docker) — modo habitual

Todo el desarrollo se hace en modo dev **sin contenedores**. Requisitos: Python 3.12 y Node 20.

```bash
./scripts/dev-setup.sh        # venv + dependencias + migraciones (SQLite) + npm install
./scripts/dev-backend.sh      # API Django en :8000   (BACKEND_PORT para cambiarlo)
./scripts/dev-frontend.sh     # Vite en :5173, /api → backend local (FRONTEND_PORT)
./scripts/test-backend.sh     # pytest  (settings: config.settings.test)
./scripts/test-frontend.sh    # Vitest
```

En este modo se usa `config.settings.local` (por defecto en `manage.py`): SQLite en `backend/db.sqlite3` (ignorado por git) y Celery en modo *eager* (las tareas corren en el mismo proceso, sin Redis). No hace falta `.env`.

> Limitación conocida: las pruebas que necesitan PostgreSQL real (p. ej. T-NFR-020) y la de arranque completo (T-ARQ-007) se ejecutan con Docker Compose o en CI, no en este modo.

## Docker Compose (para otro entorno)

`compose.yaml` queda listo para llevar el proyecto a una máquina con Docker. No se usa en el desarrollo diario.

```bash
cp .env.example .env          # completar valores; .env nunca se sube
docker compose up --build     # db, redis, api (:8000), worker, beat, frontend (:5173)
```

En Compose se usa `config.settings.dev` con PostgreSQL y Redis reales; api, worker y beat esperan a que `db` y `redis` estén sanos.

## Settings por entorno

| Módulo | Dónde | BD | Celery |
|---|---|---|---|
| `config.settings.local` | Desarrollo sin Docker (por defecto) | SQLite (archivo) | eager, sin Redis |
| `config.settings.dev` | Docker Compose | PostgreSQL | Redis |
| `config.settings.test` | pytest | SQLite en memoria (o PostgreSQL si hay `POSTGRES_HOST`) | eager |
| `config.settings.prod` | Producción | PostgreSQL | Redis — `DEBUG` siempre `False`; faltar un secreto impide arrancar |

Flujo de trabajo: ver [CONTRIBUTING.md](CONTRIBUTING.md) — rama → commits → Pull Request.
