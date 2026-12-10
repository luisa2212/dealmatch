# 04 — Tests de extracción, tareas programadas y observabilidad

> Base: SYSTEM_ARCHITECTURE §3, §4, §6; REQUIREMENTS RF-16, RF-17, RNF-05, RNF-06, RNF-10.
> **Regla de oro:** ningún test realiza solicitudes reales a tiendas. Se usan fixtures HTML/JSON grabados por tienda y un cliente HTTP/navegador simulado.

---

## 1. Extractores por tienda (`apps/extraction`) — T-EXT

### 1.1 Contrato del adaptador

| ID | Nivel | Traza | Dado / Cuando / Entonces |
|---|---|---|---|
| T-EXT-001 | U | ARQ §4, §6 | **Dado** cualquier extractor de tienda, **entonces** implementa la misma interfaz y devuelve una lista de **listados normalizados** (estructura de datos), sin acceso a la BD. |
| T-EXT-002 | U | ARQ §6 | **Entonces** (test de arquitectura) el módulo de extractores no importa modelos ORM ni realiza escrituras en BD; la persistencia ocurre solo en un servicio de aplicación de ingesta. |
| T-EXT-003 | U | RN-2, RNF-09 | **Dado** un listado normalizado, **entonces** contiene: tienda, identificador/URL del listado, título, precio (decimal), moneda, fecha/hora de consulta, disponibilidad (o desconocida), imagen (opcional), atributos detectados (opcional), envío/cargos (opcional, solo si la fuente lo da claro). |
| T-EXT-004 | U | Normalización | **Dado** el fixture HTML de Tienda A, **cuando** se extrae, **entonces** los listados esperados (lista dorada) coinciden campo por campo. |
| T-EXT-005 | U | ARQ §2 | **Dado** el fixture de Tienda B (requiere JavaScript), **cuando** se extrae, **entonces** se usa la ruta de navegación dinámica (navegador simulado) y no la estática. |
| T-EXT-006 | U | ARQ §2 ("cuando sea necesario") | **Dado** una tienda que NO requiere JavaScript, **entonces** no se inicia el navegador dinámico. |
| T-EXT-007 | U | Robustez | **Dado** HTML con un campo faltante (p. ej. sin precio), **entonces** ese listado se descarta o se marca inválido con advertencia registrada; los demás listados de la página se procesan. |
| T-EXT-008 | U | RN-8 | **Dado** un listado sin indicación de disponibilidad, **entonces** la disponibilidad normalizada es "desconocida", nunca "agotado". |
| T-EXT-009 | U | RN-7 | **Dado** un listado sin envío informado, **entonces** el envío normalizado es "no informado" (no 0). |
| T-EXT-010 | U | Robustez | **Dado** que la tienda cambió su estructura HTML (fixture "roto"), **entonces** el extractor falla de forma controlada con un error tipado de "estructura no reconocida", no con una excepción genérica. |

### 1.2 Cumplimiento y límites técnicos (RNF-10)

| ID | Nivel | Traza | Dado / Cuando / Entonces |
|---|---|---|---|
| T-EXT-020 | U | RNF-10 | **Dado** Tienda E con extracción no permitida, **cuando** se planifica la recopilación, **entonces** se omite y se registra como "omitida por política", sin realizar solicitudes. |
| T-EXT-021 | U | RNF-10 | **Dado** una pausa mínima configurada entre solicitudes para una tienda, **cuando** se procesan N páginas, **entonces** el cliente respeta esa pausa (verificado con reloj simulado). |
| T-EXT-022 | U | RNF-10 | **Dado** un máximo de solicitudes por ejecución, **entonces** no se supera. |
| T-EXT-023 | U | RNF-10 | **Dado** una ruta desautorizada por las reglas de acceso publicadas del sitio (p. ej. robots), **entonces** no se solicita. *(Fuente exacta de las reglas por tienda: configurable.)* |
| T-EXT-024 | U | RNF-10 | **Dado** respuestas 429/503, **entonces** el extractor reduce el ritmo o detiene la tienda en esa ejecución; no reintenta de forma agresiva. |
| T-EXT-025 | U | RNF-10 | **Entonces** las solicitudes se identifican con un agente de usuario configurable y honesto (no se suplanta deliberadamente). *(Propuesta — confirmar con criterio legal.)* |

### 1.3 Ingesta (servicio de aplicación)

| ID | Nivel | Traza | Dado / Cuando / Entonces |
|---|---|---|---|
| T-EXT-030 | I | ARQ §6 | **Dado** listados normalizados, **cuando** el servicio de ingesta los procesa, **entonces** crea/actualiza ofertas (T-OFF-016/017), crea historial (T-HIS-001) y ejecuta coincidencia (T-MAT). |
| T-EXT-031 | I | RN-4 | **Dado** un listado nuevo sin canónico confirmado, **entonces** queda con coincidencia pendiente y no afecta "mejor precio". |
| T-EXT-032 | I | Atomicidad | **Dado** un error a mitad de la ingesta de una tienda, **entonces** no quedan ofertas a medio escribir (transacción por listado o por lote — definir) y las de otras tiendas no se ven afectadas. |
| T-EXT-033 | I | Idempotencia | **Dado** el mismo lote ingerido dos veces, **entonces** no hay ofertas duplicadas. |

---

## 2. Tareas programadas (Celery) — T-JOB

| ID | Nivel | Traza | Dado / Cuando / Entonces |
|---|---|---|---|
| T-JOB-001 | I | RF-17 | **Entonces** existe una tarea programada de actualización de precios registrada en el planificador. |
| T-JOB-002 | U | D-01 | **Entonces** la frecuencia se lee de configuración (no codificada). Valor por defecto: **PENDIENTE-DECISIÓN (D-01)**. |
| T-JOB-003 | I | CA, ARQ §6 | **Dado** Tiendas A, B y C (C falla), **cuando** se ejecuta la actualización, **entonces** A y B se actualizan, C queda registrada como fallo y la ejecución global termina como "parcial". |
| T-JOB-004 | I | ARQ §6 | **Entonces** cada tienda se procesa como unidad independiente (subtarea), de modo que el fallo o lentitud de una no bloquea a las demás. |
| T-JOB-005 | I | RNF-05 | **Dado** una ejecución en curso, **cuando** se realizan búsquedas por la API, **entonces** responden normalmente (la extracción corre en workers separados). |
| T-JOB-006 | I | Concurrencia | **Dado** una ejecución en curso para Tienda A, **cuando** se dispara otra para A, **entonces** no se ejecutan dos simultáneas para la misma tienda. |
| T-JOB-007 | I | RF-17 | **Dado** tiendas inactivas, **entonces** no se programan. |
| T-JOB-008 | I | Robustez | **Dado** una subtarea que excede un tiempo máximo, **entonces** se cancela y se registra como fallo por tiempo. |

---

## 3. Observabilidad básica — T-OBS

| ID | Nivel | Traza | Dado / Cuando / Entonces |
|---|---|---|---|
| T-OBS-001 | I | RNF-06 | **Dado** un error en un extractor, **entonces** el registro contiene: módulo, operación, tienda, fecha/hora, tipo de error y mensaje. |
| T-OBS-002 | I | RF-16 | **Dado** una ejecución, **entonces** se persiste un registro de ejecución con inicio, fin, estado y conteos (procesados, nuevos, actualizados, inválidos, errores). |
| T-OBS-003 | I | RNF-08 | **Entonces** ningún registro contiene credenciales, tokens ni cookies de sesión (se enmascaran). |
| T-OBS-004 | I | RF-16 | **Entonces** las advertencias (p. ej. listado sin precio) se distinguen de los errores. |
| T-OBS-005 | I | RNF-06 | **Dado** un error de la API pública, **entonces** se registra internamente con contexto, mientras el usuario ve un mensaje genérico en español (T-API-013). |
