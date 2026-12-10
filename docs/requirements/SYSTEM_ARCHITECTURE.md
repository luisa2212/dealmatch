# Arquitectura del sistema

## 1. Estilo arquitectónico

DealMatch utilizará una **arquitectura monolítica modular**. El frontend y el backend estarán organizados en carpetas dentro de un mismo repositorio. No se dividirán inicialmente en repositorios o servicios de negocio independientes.

Los procesos de extracción y tareas programadas podrán ejecutarse como procesos de trabajo separados mediante Docker Compose, pero pertenecen al mismo sistema y comparten el código del backend.

## 2. Tecnologías confirmadas

| Capa | Tecnología | Responsabilidad |
|---|---|---|
| Frontend | Vue.js 3 | Interfaz de usuario |
| Componentes visuales | Vuetify 3 | Componentes y diseño responsive |
| Backend | Python + Django | Lógica de negocio y administración |
| API | Django REST Framework | Comunicación frontend/backend |
| Base de datos | PostgreSQL | Persistencia |
| Navegación dinámica | Playwright | Sitios que requieren JavaScript, cuando esté permitido |
| Tareas en segundo plano | Celery | Ejecución de trabajos programados |
| Contenedores | Docker + Docker Compose | Entorno reproducible |
| Versionamiento | Git + GitHub | Historial y colaboración |

## 3. Vista lógica

```mermaid
flowchart TB
    U[Usuario] --> FE[Frontend Vue 3 + Vuetify]
    FE --> API[API REST - Django REST Framework]
    API --> BL[Módulos de negocio Django]
    BL --> DB[(PostgreSQL)]
    BL --> FAV[Favoritos locales del navegador]
    SCH[Celery Beat / Programación] --> REDIS[(Redis)]
    REDIS --> WORK[Celery Worker]
    WORK --> EXT[Extractores por tienda]
    EXT --> SCR[Scrapy + BeautifulSoup]
    EXT --> PW[Playwright cuando sea necesario]
    SCR --> NORM[Normalización y coincidencia]
    PW --> NORM
    NORM --> DB
    ADMIN[Administrador] --> DJ[Django Admin / Área administrativa]
    DJ --> DB
```

## 4. Módulos de aplicación

- **Catálogo:** productos, marcas, categorías y especificaciones.
- **Tiendas:** datos de comercios y configuración de sus fuentes.
- **Ofertas y precios:** listados por tienda, precio actual, disponibilidad y fecha de consulta.
- **Comparación:** asociación de ofertas con productos canónicos y selección del menor precio comparable.
- **Historial:** registros históricos de cambios de precio.
- **Búsqueda:** búsqueda textual y navegación por categorías.
- **Favoritos:** almacenamiento local del navegador para la primera versión.
- **Extracción:** adaptadores/extractores específicos por tienda.
- **Administración:** mantenimiento y revisión de datos.
- **Observabilidad básica:** registros de ejecución, advertencias y errores.

## 5. Organización de carpetas propuesta

```text
dealmatch/
├── frontend/
│   ├── src/
│   │   ├── assets/
│   │   ├── components/
│   │   ├── layouts/
│   │   ├── views/
│   │   ├── router/
│   │   ├── services/
│   │   └── stores/
│   └── package.json
├── backend/
│   ├── config/
│   ├── apps/
│   │   ├── catalog/
│   │   ├── stores/
│   │   ├── offers/
│   │   ├── comparison/
│   │   ├── price_history/
│   │   ├── extraction/
│   │   └── favorites_support/
│   ├── common/
│   └── manage.py
├── docs/
├── docker/
├── scripts/
├── .env.example
├── .gitignore
├── compose.yaml
└── README.md
```

Los favoritos del MVP se implementan en frontend; `favorites_support` solo se mantendrá si se necesita lógica compartida en backend. No crear una API de cuentas de usuario sin aprobar ese alcance.

## 6. Principios de comunicación

- El frontend consume la API REST.
- La lógica de negocio y persistencia se mantiene en Django.
- Los extractores no deben escribir directamente en la base de datos desde lógica dispersa: deben entregar datos normalizados a servicios de aplicación.
- Las tareas de extracción se ejecutan en segundo plano.
- Un fallo en una tienda no debe impedir procesar las demás tiendas.
- El frontend no debe depender de que una tienda externa responda durante una búsqueda.

## 7. Decisiones pendientes

- Frecuencia inicial de actualización de precios.
- Proveedor y configuración exacta de autenticación Google para administradores.
- Método de búsqueda textual avanzada si el volumen de datos lo requiere.
- Estrategia de despliegue de producción.
