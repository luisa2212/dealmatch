# 01 — Matriz de trazabilidad (requisito → tests)

> Cada requisito de los documentos base debe tener al menos un test. Un requisito sin test = hueco que bloquea la Definición de Terminado.

## Requisitos funcionales

| Requisito | Tests |
|---|---|
| RF-01 Buscar por nombre/palabras clave | T-SRC-001…005, 012 · T-API-001, 002 · T-FE-040, 041 · T-E2E-001, 002 |
| RF-02 Explorar por categoría | T-CAT-001, 002 · T-SRC-007, 008 · T-API-003, 004 · T-FE-003, 043 · T-E2E-003 |
| RF-03 Resultados en tarjetas | T-API-001 · T-FE-020…028, 041 · T-E2E-001 |
| RF-04 Tarjeta: imagen, nombre, precio | T-API-001 · T-FE-020, 025, 026 |
| RF-05 Abrir detalle | T-API-005, 011 · T-FE-024 · T-E2E-001 |
| RF-06 Detalle: imagen, descripción, especificaciones | T-CAT-006, 007 · T-API-005 · T-FE-060…062 |
| RF-07 Lista de tiendas y precios | T-API-006 · T-FE-063 · T-E2E-004 |
| RF-08 Destacar precio más económico comparable y vigente | T-CMP-001…014 · T-API-007, 017 · T-FE-064, 065 · T-E2E-004, 009 |
| RF-09 Enlace a tienda externa | T-OFF-014 · T-API-016 · T-FE-069 · T-E2E-005 |
| RF-10 Conservar históricos | T-OFF-016 · T-HIS-001…003 |
| RF-11 Consultar historial | T-HIS-004…008 · T-API-009 · T-FE-070…073 · T-E2E-006 |
| RF-12 Favoritos | T-FE-027, 074 · T-FAV-001…012 · T-E2E-007, 008 |
| RF-13 Gestionar tiendas | T-STO-001…006 · T-ADM-001…003 |
| RF-14 Gestionar categorías | T-CAT-004, 005 · T-ADM-004 |
| RF-15 Productos y coincidencias | T-MAT-001…011 · T-ADM-005…008 · T-E2E-009 |
| RF-16 Recopilaciones y errores | T-ADM-009, 010 · T-OBS-001…005 · T-E2E-009 |
| RF-17 Tareas programadas | T-JOB-001…008 |
| RF-18 Fecha/hora última consulta | T-OFF-013 · T-API-006, 008 · T-FE-066 |

## Requisitos no funcionales

| Requisito | Tests |
|---|---|
| RNF-01 Responsive | T-RSP-001…007 · T-E2E-013 · T-VIS-032 |
| RNF-02 Español, modo claro | T-RSP-008…010 · T-API-013 |
| RNF-03 Monolito modular, un repo | T-ARQ-001, 006, 007 |
| RNF-04 Responsabilidades separadas | T-ARQ-002…005 · T-EXT-001, 002 |
| RNF-05 Extracción no bloquea búsquedas | T-SRC-009 · T-JOB-004, 005 · T-NFR-010, 011 · T-E2E-011 |
| RNF-06 Errores con contexto | T-OBS-001, 005 · T-ADM-010 |
| RNF-07 No equiparar variantes incompatibles | T-CAT-009 · T-MAT-001, 002, 004 · T-NFR-021 |
| RNF-08 Sin credenciales en repo | T-STO-005 · T-AUT-004 · T-OBS-003 · T-NFR-001…004 · T-ADM-011 |
| RNF-09 Moneda y fecha conservadas | T-OFF-003…006 · T-NFR-020 |
| RNF-10 Respetar condiciones de sitios | T-STO-004 · T-EXT-020…025 · T-NFR-030, 031 |

## Reglas de negocio

| Regla | Tests |
|---|---|
| RN-1 USD | T-OFF-005 · D-05, D-13 |
| RN-2 Precio ↔ tienda + listado + fecha | T-OFF-001…003 · T-EXT-003 |
| RN-3 Mejor precio solo entre mismo producto/coincidencia aprobada | T-CMP-002, 003 · T-HIS-008 · T-API-007 |
| RN-4 Característica no confirmada → pendiente o separada | T-MAT-002, 005, 011 · T-EXT-031 |
| RN-5 No presentar como tiempo real | T-OFF-013 · T-API-008 · T-FE-066 |
| RN-6 Enlace a página externa | T-OFF-014 · T-API-016 · T-FE-069 |
| RN-7 Envío/impuestos solo si claro y comparable | T-OFF-011, 012 · T-CMP-008, 009 · T-EXT-009 · T-FE-068 |
| RN-8 Disponibilidad desconocida ≠ agotado | T-OFF-009, 010 · T-EXT-008 · T-FE-067 |

## Criterios de aceptación generales (REQUIREMENTS §5)

| Criterio | Tests |
|---|---|
| Búsqueda relevante o vacío comprensible | T-SRC-001, 004 · T-FE-082 · T-E2E-002 |
| Detalle permite comparar | T-API-006 · T-E2E-004 |
| Más económica clara sin ocultar demás | T-CMP-005 · T-FE-064, 065 |
| Acceso a tienda de origen | T-E2E-005 |
| Historial con fechas y valores | T-HIS-001, 005 · T-E2E-006 |
| Favoritos en navegador sin cuenta | T-FAV-001…004 · T-API-014 |
| Admin mantiene datos y revisa dudosas | T-ADM-001…008 · T-E2E-009 |
| Errores de extracción no detienen otras tiendas | T-JOB-003, 004 · T-E2E-011 |

## Flujos, UI y visual

| Fuente | Tests |
|---|---|
| USER_FLOWS §1–§7 | T-E2E-001…013 · T-AUT-001…007 |
| UI §1 páginas | Inicio T-FE-001…006 · Resultados T-FE-040…044 · Categoría T-FE-043 · Detalle T-FE-060…074 · Favoritos T-FAV · Acceso admin T-AUT · Panel/tiendas/categorías/productos/recopilaciones T-ADM |
| UI §8 estados | T-FE-080…085 · T-E2E-012 |
| UI §9–§10 | T-RSP-001…010 |
| VISUAL_BRIEF_MASCOT | T-VIS-001…033 |
