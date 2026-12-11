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

## Un comando por entorno

| Dónde | Comando | Qué levanta |
|---|---|---|
| Aquí (desarrollo, sin Docker) | `npm run dev` | backend Django (:8000, SQLite) + frontend Vite (:5173) |
| Otro entorno con Docker | `docker compose up --build` (o `docker-compose up --build`) | frontend (:5173) + API (:8000) + PostgreSQL + Redis + worker + beat |

## Desarrollo (sin Docker) — modo habitual

Requisitos: Python 3.12 y Node 20. Desde la raíz del repositorio:

```bash
npm run dev            # la primera vez prepara el entorno solo (venv, dependencias, migraciones, npm install)
npm test               # pruebas backend (pytest) + frontend (Vitest)
```

Otros comandos: `npm run setup`, `npm run dev:backend`, `npm run dev:frontend`, `npm run test:backend`, `npm run test:frontend`.
Puertos: `BACKEND_PORT` (8000) y `FRONTEND_PORT` (5173). Ctrl+C apaga los dos procesos.

En este modo se usa `config.settings.local`: SQLite en `backend/db.sqlite3` (ignorado por git) y Celery en modo *eager* (sin Redis). No hace falta `.env`.

> Limitación conocida: las pruebas que necesitan PostgreSQL real (p. ej. T-NFR-020) y la de arranque completo (T-ARQ-007) se ejecutan con Docker Compose o en CI, no en este modo.

## Docker Compose (otro entorno)

```bash
docker compose up --build     # o: docker-compose up --build   ·  también: npm run docker:up
```

- Un solo comando levanta **frontend, backend y base de datos** (más Redis). Worker y beat **no arrancan** (D-01, captura única): solo con `docker compose --profile programado up`.
- La API **carga los datos de la demo** (`backend/capture/snapshot.json`) al arrancar; cargarlos dos veces no duplica nada.
- **No necesita `.env`**: trae valores por defecto **solo para desarrollo**. Para cambiarlos, y siempre en producción, copia `.env.example` a `.env` y complétalo; `.env` nunca se sube.
- La API aplica las migraciones al arrancar y espera a que PostgreSQL y Redis estén sanos.

## Datos de la demo (captura única)

Los datos reales ya están en el repositorio, en `backend/capture/snapshot.json`, y se cargan solos con `npm run dev` (primera vez) y con `docker compose up`. No hace falta red.

| Comando | Qué hace |
|---|---|
| `npm run datos:cargar` | Carga la captura en la BD local (idempotente) |
| `npm run datos:reiniciar` | Borra la BD local, migra y carga la captura |
| `npm run docker:datos` | Carga la captura dentro del contenedor `api` |
| `npm run datos:capturar` | **Usa la red**: vuelve a capturar de las fuentes y regenera la captura |

Fuentes y licencias: ver [`backend/capture/FUENTES.md`](backend/capture/FUENTES.md).

## Settings por entorno

| Módulo | Dónde | BD | Celery |
|---|---|---|---|
| `config.settings.local` | Desarrollo sin Docker (por defecto) | SQLite (archivo) | eager, sin Redis |
| `config.settings.dev` | Docker Compose | PostgreSQL | Redis |
| `config.settings.test` | pytest | SQLite en memoria (o PostgreSQL si hay `POSTGRES_HOST`) | eager |
| `config.settings.prod` | Producción | PostgreSQL | Redis — `DEBUG` siempre `False`; faltar un secreto impide arrancar |

Flujo de trabajo: ver [CONTRIBUTING.md](CONTRIBUTING.md) — rama → commits → Pull Request.

## API pública
Contrato de la API de solo lectura en [`docs/api/API_PUBLICA.md`](docs/api/API_PUBLICA.md).

## Pruebas de punta a punta y panel administrativo

- `npm run test:e2e` — los 7 flujos de USER_FLOWS (13 pruebas) en escritorio y móvil con Playwright. Usa datos ficticios en una base aparte; no toca la demo ni sale a internet.
- Panel: `http://localhost:8000/admin/`. Solo entran los correos de `ADMIN_ALLOWED_EMAILS` iniciando sesión con Google (`GOOGLE_OAUTH_CLIENT_ID`). En desarrollo sin credenciales de Google se entra escribiendo el correo `admin@dealmatch.local`. No hay contraseñas ni borrado físico: solo desactivar.
