# 09 — Decisiones pendientes que bloquean tests

> Regla: estos tests existen desde el inicio marcados `PENDIENTE-DECISIÓN` (omitidos con motivo visible). **No se inventa la regla**: cuando el equipo decide, se escribe el test con el valor acordado, se ve fallar y se implementa.

| ID | Decisión | Origen | Tests afectados | Opciones a considerar |
|---|---|---|---|---|
| D-01 | ~~Frecuencia inicial de actualización de precios~~ **DECIDIDA: captura única para la demo** (ver §Decisiones tomadas) | ARQ §7 | T-JOB-002 | — |
| D-02 | Umbral para considerar un precio "desactualizado" y si deja de ser "vigente" para Mejor precio | RF-08 ("vigentes"), UI §8 | T-CMP-013, T-FE-084 | Relativo a D-01 (p. ej. 2× la frecuencia) |
| D-03 | Desempate cuando dos ofertas tienen el mismo precio más bajo | RF-08 | T-CMP-011 | Ambas "Mejor precio" / la consultada más recientemente / sin desempate |
| D-04 | ¿Una oferta declarada "agotado" por la tienda puede ser "Mejor precio"? | RF-08, RN-8 | T-CMP-012 | Excluir agotadas / incluir con aviso |
| D-05 | Ofertas en moneda distinta de USD: ¿se excluyen o se convierten? | RN-1, RNF-09 | T-CMP-010 | Excluir de la comparación (recomendado para MVP) / convertir con tasa y fecha |
| D-06 | Mecanismo exacto de Google OAuth y lista de correos autorizados | ARQ §7, USER_FLOWS §7 | T-AUT-006, T-AUT-007 | Biblioteca/proveedor; lista exacta vs. dominio |
| D-07 | Método de búsqueda textual avanzada | ARQ §7 | T-SRC-003, T-SRC-010 | Búsqueda simple en BD / búsqueda de texto completo de PostgreSQL |
| D-08 | Estrategia de despliegue de producción | ARQ §7 | T-ARQ-007 (variante prod), T-NFR-005 | — |
| D-09 | ¿Se guarda un registro histórico cuando el precio no cambia? | RF-10 | T-HIS-003 | Solo cambios + "última consulta" / cada consulta |
| D-10 | ¿Se muestra "Mejor precio" si solo hay una oferta comparable? | RF-08, UI §4 | T-CMP-006 | Sí / No (no hay comparación) |
| D-11 | Política de aprobación automática de coincidencias (umbral) vs. siempre manual | RN-4, RF-15 | T-MAT-003 | Solo manual en MVP / automática con todas las características confirmadas |
| D-12 | Umbral de rendimiento de búsqueda bajo carga de extracción | RNF-05 | T-NFR-010 | Tiempo máximo de respuesta (p. ej. percentil 95) |
| D-13 | Formato monetario visible (`$` vs `US$`) | RN-1, UI | T-FE-028 | — |
| D-14 | Herramientas de prueba (pytest, Vitest, Playwright Test, etc.) | 00_PLAN §3 | Toda la suite | Aprobar la propuesta del plan maestro |


## Decisiones tomadas (demo)

| ID | Decisión | Efecto en la suite |
|---|---|---|
| D-01 | **Captura única** para la demo, por scraping de páginas públicas o datasets abiertos. No hay actualización periódica. El código de tareas programadas se conserva **apagado** (`EXTRACTION_SCHEDULE_ENABLED=false`; worker y beat en el perfil opcional `programado` de Docker Compose). | T-JOB-* siguen corriendo como pruebas unitarias del código apagado; `test_programacion_apagada_por_defecto` garantiza que nada se programa solo. |
| D-02 | No aplica a la demo: todas las ofertas muestran su fecha real de consulta; no se calcula "desactualizado". | T-CMP-013 sigue omitida. |
| D-11 | En la demo, las coincidencias las fija el **plan de captura revisado** (`backend/capture/plan_panama.json`): cada página o fila apunta a su producto y se registra como aprobación manual ("aprobada en la revisión del plan de captura"). | `test_ingesta_curada_aprueba_manual_y_toma_imagen`. |
| D-15 | **5 categorías × 25 productos, cada uno en ≥ 2 tiendas**: Medicamentos, Supermercado, Maquillaje, Electrónicos, Hogar. Lo que no cumple se desactiva (baja lógica), no se borra. Las 5 categorías iniciales de REQUIREMENTS §4 quedan en la BD desactivadas. | `test_limites_desactivan_sin_borrar`, `test_capturar_plan_cba_*`. |
| D-16 | **Datasets de ACODECO sin enlace a tienda** (precios tomados en locales físicos): el enlace de la oferta apunta a la ficha oficial del dataset en datosabiertos.gob.pa, con la farmacia/supermercado y el producto como parámetros. Desviación consciente de RN-2 ("enlace al listado"). | `test_cabamed_normaliza_farmacia_producto_fecha_y_enlace`. |
| D-17 | **Fechas de los datasets**: CABAMED = 18-sep-2019; Canasta Básica = un registro por mes (ene–jun 2022, fechado el día 15 porque el dataset es mensual). Se muestran siempre; nunca se presentan como precios actuales. | `test_cba_un_listado_por_mes_y_supermercado_sin_celdas_vacias`. |
| D-06 (parcial) | **Mecanismo propuesto, pendiente de aprobar**: botón "Iniciar sesión con Google" (Google Identity Services) y validación del ID token (audiencia = `GOOGLE_OAUTH_CLIENT_ID`, emisor de Google, correo verificado). Autorización por **lista exacta** `ADMIN_ALLOWED_EMAILS`, leída en cada petición; nunca por dominio; lista vacía = nadie entra. Sin contraseñas. En desarrollo sin credenciales, verificador de desarrollo que solo funciona con DEBUG. **Falta**: la lista real de correos y el Client ID de Google. | `tests/admin/test_iter11_acceso.py` |
| E2E | Las pruebas de punta a punta corren con **datos canónicos ficticios** (00 §5) en una base propia (`config.settings.e2e`), sin red externa; no tocan la captura de la demo. Comando: `npm run test:e2e`. T-E2E-011 se adapta a la captura única: la recopilación se simula en proceso. | `frontend/tests/e2e/` |
| DS-04 | **Mascota y logotipo v1** en SVG (topo con lentes y lupa, paleta de DESIGN.md §7). Pasa los criterios automatizables T-VIS-020…033; los de revisión humana (T-VIS-001…010) quedan pendientes en `docs/design/IDENTIDAD_VISUAL.md`. | `tests/unit/fase5/` |
