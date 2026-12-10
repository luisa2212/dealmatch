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

## Entorno de desarrollo

Requisitos: Docker + Docker Compose (o Python 3.12 y Node 20 para trabajar sin contenedores).

```bash
cp .env.example .env          # completar valores; .env nunca se sube
docker compose up --build     # db, redis, api (:8000), worker, beat, frontend (:5173)
```

Sin Docker:

```bash
cd backend && python -m venv .venv && .venv/bin/pip install -r requirements/dev.txt
.venv/bin/python -m pytest            # tests backend (settings: config.settings.test)
cd ../frontend && npm install && npm test   # tests frontend (Vitest)
```

Settings por entorno: `config.settings.dev`, `config.settings.test`, `config.settings.prod` (en prod `DEBUG` siempre es `False` y faltar un secreto impide arrancar).

Flujo de trabajo: ver [CONTRIBUTING.md](CONTRIBUTING.md) — rama → commits → Pull Request.
