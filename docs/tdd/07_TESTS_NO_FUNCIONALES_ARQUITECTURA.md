# 07 — Tests no funcionales y de arquitectura

> Base: REQUIREMENTS §2 (RNF-01…RNF-10); SYSTEM_ARCHITECTURE §1, §4, §5, §6.

---

## 1. Arquitectura modular — T-ARQ

| ID | Nivel | Traza | Dado / Cuando / Entonces |
|---|---|---|---|
| T-ARQ-001 | U | RNF-03, ARQ §1, §5 | **Entonces** un solo repositorio contiene `frontend/`, `backend/`, `docs/`, `docker/`, `scripts/`, `.env.example`, `.gitignore`, `compose.yaml`, `README.md`. |
| T-ARQ-002 | U | ARQ §5 | **Entonces** `backend/apps/` contiene los módulos: catalog, stores, offers, comparison, price_history, extraction (y favorites_support **solo** si existe lógica de backend justificada). |
| T-ARQ-003 | U | RNF-04 | **Entonces** (reglas de dependencia) extraction no depende de modelos de catalog/offers; solo produce datos normalizados para el servicio de ingesta. |
| T-ARQ-004 | U | RNF-04 | **Entonces** price_history no modifica ofertas; comparison no realiza solicitudes de red; las vistas API no contienen reglas de negocio (delegan en servicios). |
| T-ARQ-005 | U | ARQ §5 | **Entonces** si `favorites_support` existe, no expone endpoints de cuentas de usuario. |
| T-ARQ-006 | I | ARQ §1 | **Entonces** `compose.yaml` define servicios web/API, worker y planificador que usan la **misma** imagen/código de backend, más PostgreSQL y Redis. |
| T-ARQ-007 | I | ARQ §1 | **Cuando** se levanta el stack con Compose en limpio, **entonces** las migraciones aplican y la API responde (prueba de humo). |

## 2. Seguridad y configuración — T-NFR (seguridad)

| ID | Nivel | Traza | Dado / Cuando / Entonces |
|---|---|---|---|
| T-NFR-001 | U | RNF-08 | **Entonces** el escáner de secretos no encuentra claves, tokens, contraseñas ni secretos OAuth en el repositorio (incluido historial Git). |
| T-NFR-002 | U | RNF-08 | **Entonces** `.gitignore` excluye `.env` y archivos de credenciales. |
| T-NFR-003 | U | RNF-08 | **Entonces** `.env.example` lista todas las variables necesarias con valores ficticios/vacíos. |
| T-NFR-004 | I | RNF-08 | **Dado** que falta una variable obligatoria, **cuando** arranca el backend, **entonces** falla temprano con mensaje claro (sin imprimir valores sensibles). |
| T-NFR-005 | I | Seguridad | **Entonces** en configuración de producción el modo depuración está desactivado. |

## 3. Rendimiento y no bloqueo — T-NFR (rendimiento)

| ID | Nivel | Traza | Dado / Cuando / Entonces |
|---|---|---|---|
| T-NFR-010 | I | RNF-05 | **Dado** el worker ejecutando extracción pesada, **entonces** el tiempo de respuesta de búsqueda no se degrada más allá de un umbral acordado. *(Umbral numérico: definir — no está en los documentos.)* |
| T-NFR-011 | I | ARQ §6 | **Entonces** ninguna ruta de la API pública invoca extractores ni navegación dinámica de forma síncrona. |

## 4. Registro de errores — T-NFR (observabilidad)

Ver T-OBS-001…005 (RNF-06).

## 5. Integridad del dato — T-NFR (datos)

| ID | Nivel | Traza | Dado / Cuando / Entonces |
|---|---|---|---|
| T-NFR-020 | I | RNF-09 | **Entonces** a nivel de BD, precio, moneda y fecha de consulta son obligatorios (restricciones NOT NULL / CHECK), no solo validados en código. |
| T-NFR-021 | I | RNF-07 | **Entonces** no existe en BD ninguna comparación que mezcle ofertas con coincidencia no aprobada (consulta de integridad como test). |

## 6. Cumplimiento con sitios externos — T-NFR (legal)

| ID | Nivel | Traza | Verificación |
|---|---|---|---|
| T-NFR-030 | M | RNF-10 | Lista de verificación por tienda **antes** de activarla: términos de uso revisados, reglas de acceso del sitio revisadas, límites configurados, extracción permitida = sí/no documentada, responsable y fecha de revisión. |
| T-NFR-031 | U | RNF-10 | **Entonces** una tienda no puede activarse para recopilación sin que su registro de revisión de cumplimiento esté completo (regla de validación). *(Propuesta que operacionaliza RNF-10 — confirmar.)* |

## 7. Responsive e idioma

Ver T-RSP-001…010 (RNF-01, RNF-02).
