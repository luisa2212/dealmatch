# 09 — Decisiones pendientes que bloquean tests

> Regla: estos tests existen desde el inicio marcados `PENDIENTE-DECISIÓN` (omitidos con motivo visible). **No se inventa la regla**: cuando el equipo decide, se escribe el test con el valor acordado, se ve fallar y se implementa.

| ID | Decisión | Origen | Tests afectados | Opciones a considerar |
|---|---|---|---|---|
| D-01 | Frecuencia inicial de actualización de precios | ARQ §7 | T-JOB-002 | Diaria / cada N horas / por tienda |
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
