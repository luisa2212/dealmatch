# 02 — Tests de dominio y backend

> Base: REQUIREMENTS.md, SYSTEM_ARCHITECTURE.md §4. Nivel por defecto: **U** (unitario) salvo que se indique **I** (integración con BD).
> Abreviaturas de traza: RN-n = Regla de negocio n (REQUIREMENTS §3); CA = Criterios de aceptación generales (REQUIREMENTS §5).

---

## 1. Catálogo (`apps/catalog`) — T-CAT

| ID | Nivel | Traza | Dado / Cuando / Entonces |
|---|---|---|---|
| T-CAT-001 | I | REQ §4 | **Dado** una BD recién migrada con datos iniciales, **cuando** se listan categorías activas, **entonces** existen exactamente: Tecnología y electrónica; Computadoras y accesorios; Electrodomésticos; Hogar y muebles; Belleza y cuidado personal. |
| T-CAT-002 | I | REQ §4 ("datos, no lógica rígida") | **Dado** que se crea una categoría nueva desde datos, **cuando** se consulta el catálogo, **entonces** aparece sin cambios de código. |
| T-CAT-003 | U | REQ §4 | **Dado** el código de dominio, **cuando** se busca una enumeración/constante con nombres de categorías, **entonces** no existe (test de arquitectura: las categorías no están codificadas). |
| T-CAT-004 | I | UI §7, RF-14 | **Dado** una categoría, **cuando** se desactiva, **entonces** no se elimina físicamente, deja de listarse públicamente y sus productos conservan la referencia. |
| T-CAT-005 | I | RF-14 | **Dado** dos categorías, **cuando** se intenta crear otra con el mismo nombre (sin distinguir mayúsculas/acentos — *propuesta*), **entonces** se rechaza. |
| T-CAT-006 | U | RF-06 | **Dado** un producto canónico, **entonces** puede tener nombre, marca, modelo, descripción, imágenes (0..n) y especificaciones clave-valor (0..n). |
| T-CAT-007 | U | RF-06, UI §4 | **Dado** un producto sin descripción, imágenes ni especificaciones, **cuando** se construye su representación, **entonces** es válida y los campos ausentes se marcan como no disponibles (no rompen). |
| T-CAT-008 | I | UI §5 | **Dado** un producto desactivado, **cuando** se consulta por ID, **entonces** se informa estado "inactivo" (no error 500) para que favoritos pueda mostrarlo apropiadamente. |
| T-CAT-009 | U | RNF-07 | **Dado** un producto canónico, **entonces** sus atributos de variante relevantes (p. ej. capacidad, color, tamaño, voltaje) se almacenan de forma estructurada para que la coincidencia pueda compararlos. |

---

## 2. Tiendas (`apps/stores`) — T-STO

| ID | Nivel | Traza | Dado / Cuando / Entonces |
|---|---|---|---|
| T-STO-001 | I | RF-13 | **Dado** datos válidos (nombre, URL base, logo opcional), **cuando** se crea una tienda, **entonces** queda activa y persistida. |
| T-STO-002 | I | RF-13, UI §7 | **Dado** una tienda activa, **cuando** se desactiva, **entonces** no se borra, sus ofertas dejan de ser "vigentes" y no participa en nuevas recopilaciones. |
| T-STO-003 | U | ARQ §4 (configuración de fuentes) | **Dado** una tienda, **entonces** tiene configuración de fuente: tipo de extractor, si requiere JavaScript, si la extracción está permitida, y límites técnicos (pausa entre solicitudes, máximo de solicitudes). |
| T-STO-004 | U | RNF-10 | **Dado** una tienda con "extracción permitida = falso", **cuando** se evalúa si puede recopilarse, **entonces** la respuesta es no. |
| T-STO-005 | U | RNF-08 | **Dado** la configuración de una tienda, **entonces** no contiene campos de credenciales en texto plano; cualquier secreto se referencia por nombre de variable de entorno. |
| T-STO-006 | U | UI §4 | **Dado** una tienda sin logo, **cuando** se representa, **entonces** se muestra solo el nombre (logo es opcional). |

---

## 3. Ofertas y precios (`apps/offers`) — T-OFF

| ID | Nivel | Traza | Dado / Cuando / Entonces |
|---|---|---|---|
| T-OFF-001 | U | RN-2 | **Dado** un precio sin tienda, **cuando** se valida, **entonces** se rechaza. |
| T-OFF-002 | U | RN-2 | **Dado** un precio sin listado/oferta de tienda, **cuando** se valida, **entonces** se rechaza. |
| T-OFF-003 | U | RN-2, RNF-09 | **Dado** un precio sin fecha/hora de consulta, **cuando** se valida, **entonces** se rechaza. |
| T-OFF-004 | U | RNF-09 | **Dado** un precio sin moneda, **cuando** se valida, **entonces** se rechaza. |
| T-OFF-005 | U | RN-1 | **Dado** un precio capturado en Panamá sin conversión, **entonces** su moneda por defecto de referencia es USD. |
| T-OFF-006 | U | RNF-09 | **Dado** un precio capturado en una moneda distinta, **cuando** se guarda, **entonces** se conserva la moneda original (no se convierte silenciosamente). |
| T-OFF-007 | U | Integridad | **Dado** un precio ≤ 0 o no numérico, **cuando** se valida, **entonces** se rechaza. |
| T-OFF-008 | U | Integridad | **Dado** "1,299.99" o "$1299.99" desde la fuente, **cuando** se normaliza, **entonces** el valor es decimal exacto 1299.99 (sin errores de coma flotante). |
| T-OFF-009 | U | RN-8 | **Dado** una oferta cuya disponibilidad no pudo recopilarse, **cuando** se representa, **entonces** su estado es "no confirmado / no disponible", **nunca** "agotado". |
| T-OFF-010 | U | RN-8 | **Dado** que la tienda declara explícitamente "agotado", **entonces** el estado es "agotado" y se atribuye como dato de la tienda. |
| T-OFF-011 | U | RN-7 | **Dado** una oferta sin datos de envío/impuestos, **cuando** se representa, **entonces** el precio se marca como "precio publicado" y no como costo final. |
| T-OFF-012 | U | RN-7 | **Dado** que la fuente proporciona envío de forma clara y estructurada, **entonces** se guarda como componente separado del precio publicado (no se suma de forma implícita). |
| T-OFF-013 | U | RF-18, RN-5 | **Dado** una oferta, **cuando** se representa, **entonces** incluye la fecha y hora de la última consulta; si no existe, la oferta no puede presentarse con precio. |
| T-OFF-014 | U | RF-09, RN-6 | **Dado** una oferta, **entonces** contiene una URL externa absoluta (http/https) de la página de la tienda; una URL relativa o inválida se rechaza. |
| T-OFF-015 | U | RF-08 ("vigentes") | **Dado** una oferta de tienda inactiva o listado retirado, **cuando** se evalúa vigencia, **entonces** no es vigente. |
| T-OFF-016 | I | RF-10 | **Dado** una oferta existente, **cuando** llega un nuevo precio para el mismo listado, **entonces** se actualiza el precio actual **y** se crea registro histórico (ver T-HIS). |
| T-OFF-017 | I | Integridad | **Dado** la misma tienda y la misma URL de listado, **cuando** se procesa dos veces, **entonces** no se duplica la oferta (identidad tienda + identificador de listado). |

---

## 4. Historial de precios (`apps/price_history`) — T-HIS

| ID | Nivel | Traza | Dado / Cuando / Entonces |
|---|---|---|---|
| T-HIS-001 | I | RF-10 | **Dado** una oferta con precio 100.00, **cuando** se detecta 90.00, **entonces** el historial contiene ambos registros con su fecha de consulta y moneda. |
| T-HIS-002 | I | RF-10 | **Dado** un registro histórico, **cuando** cambia el precio actual, **entonces** el registro histórico anterior no se modifica (inmutable). |
| T-HIS-003 | I | RF-10 | **Dado** una consulta que detecta el **mismo** precio, **entonces** se conserva evidencia de la consulta (al menos la fecha de última consulta se actualiza). *Política de deduplicar registros idénticos: ver 09_DECISIONES (D-09).* |
| T-HIS-004 | I | RF-11, CA | **Dado** un producto con ofertas en A y B, **cuando** se pide su historial, **entonces** cada registro indica a qué oferta/tienda pertenece. |
| T-HIS-005 | I | RF-11 | **Dado** registros desordenados, **cuando** se consulta el historial, **entonces** se devuelven ordenados por fecha ascendente. |
| T-HIS-006 | U | UI §6 | **Dado** registros el día 1 y el día 10 sin datos intermedios, **cuando** se construye la serie, **entonces** no se generan puntos sintéticos entre días 2–9 (los huecos se representan como huecos). |
| T-HIS-007 | I | RF-11 | **Dado** un producto sin historial, **cuando** se consulta, **entonces** se devuelve lista vacía (no error). |
| T-HIS-008 | I | RN-3 | **Dado** una oferta con coincidencia pendiente o rechazada, **cuando** se consulta el historial del producto, **entonces** esa oferta no aparece en el historial del producto canónico. |

---

## 5. Coincidencias de productos (`apps/comparison` – matching) — T-MAT

| ID | Nivel | Traza | Dado / Cuando / Entonces |
|---|---|---|---|
| T-MAT-001 | U | RNF-07 | **Dado** un listado "Teléfono X 256GB Negro" y el canónico P1 (128 GB), **cuando** se evalúa coincidencia, **entonces** NO se aprueba como equivalente. |
| T-MAT-002 | U | RN-4 | **Dado** un listado "Teléfono X Negro" sin capacidad indicada, **cuando** se evalúa contra P1, **entonces** queda **pendiente de revisión** (no aprobada automáticamente). |
| T-MAT-003 | U | RN-4 | **Dado** un listado con todas las características importantes iguales a P1, **cuando** se evalúa, **entonces** puede aprobarse (automática o manualmente según política). |
| T-MAT-004 | U | RNF-07 | **Dado** variantes distintas en color/tamaño/voltaje marcadas como relevantes para la categoría, **entonces** no se consideran equivalentes. |
| T-MAT-005 | U | RN-4 | **Dado** un listado que no se parece a ningún canónico, **entonces** se mantiene separado (nuevo candidato), no se fuerza la asociación. |
| T-MAT-006 | U | Integridad | **Dado** estados posibles de coincidencia, **entonces** solo existen: pendiente, aprobada, rechazada (separada). Transiciones válidas: pendiente→aprobada, pendiente→rechazada, aprobada→rechazada (corrección admin), rechazada→aprobada (corrección admin). |
| T-MAT-007 | I | RF-15, FLUJO-6 | **Dado** una coincidencia pendiente, **cuando** el admin la aprueba, **entonces** la oferta entra en la comparación del producto. |
| T-MAT-008 | I | RF-15, FLUJO-6 | **Dado** una coincidencia aprobada errónea, **cuando** el admin la rechaza, **entonces** la oferta sale de la comparación y del historial del producto (sin borrar sus registros). |
| T-MAT-009 | I | FLUJO-6 | **Dado** una oferta asociada a P1, **cuando** el admin la reasigna a P2, **entonces** se mueve completa (oferta + historial) y queda registrado quién y cuándo. |
| T-MAT-010 | U | Normalización | **Dado** "128GB", "128 GB", "128 gb", **cuando** se normaliza capacidad, **entonces** los tres equivalen. |
| T-MAT-011 | I | RN-4 | **Dado** que una recopilación re-procesa un listado ya rechazado manualmente, **entonces** el sistema no lo vuelve a aprobar automáticamente. |

---

## 6. Comparación y "Mejor precio" (`apps/comparison`) — T-CMP

> Fixture de referencia (00_PLAN §5): P1 con A=799 (aprobada), B=779 (aprobada), C=749 (**pendiente**), D=700 (**tienda inactiva**). Esperado: mejor = B.

| ID | Nivel | Traza | Dado / Cuando / Entonces |
|---|---|---|---|
| T-CMP-001 | U | RF-08 | **Dado** el fixture P1, **cuando** se calcula el mejor precio, **entonces** es Tienda B, 779.00 USD. |
| T-CMP-002 | U | RN-3 | **Dado** una oferta más barata con coincidencia pendiente, **entonces** no se destaca como mejor precio. |
| T-CMP-003 | U | RN-3 | **Dado** una oferta más barata con coincidencia rechazada, **entonces** no se destaca. |
| T-CMP-004 | U | RF-08 ("vigentes") | **Dado** una oferta más barata de tienda inactiva, **entonces** no se destaca. |
| T-CMP-005 | U | CA ("sin ocultar las demás") | **Dado** el fixture, **cuando** se devuelve la comparación, **entonces** todas las ofertas aprobadas y vigentes están presentes; solo una tiene marca "mejor precio". |
| T-CMP-006 | U | RF-08 | **Dado** un producto con una sola oferta comparable, **entonces** se puede destacar como mejor precio (*o no — ver D-10*). |
| T-CMP-007 | U | RF-08 | **Dado** un producto sin ofertas comparables, **entonces** no hay mejor precio y no se produce error. |
| T-CMP-008 | U | RN-7 | **Dado** A=50 + envío 10 (claro) y B=55 sin dato de envío, **entonces** la comparación usa el precio publicado de ambas (50 vs 55) y señala que los cargos pueden no estar incluidos; **no** suma envío solo a A. |
| T-CMP-009 | U | RN-7 | **Dado** que ambas fuentes informan envío de forma clara y comparable, **entonces** la comparación puede usar precio + envío y lo indica explícitamente. |
| T-CMP-010 | U | RNF-09 / D-05 | **Dado** ofertas en monedas distintas, **entonces** no se comparan entre sí para "mejor precio" sin conversión aprobada (ver D-05). |
| T-CMP-011 | U | D-03 | Empate de precio: **PENDIENTE-DECISIÓN** (ver D-03). |
| T-CMP-012 | U | D-04 | Oferta "agotado" declarada por la tienda: ¿elegible? **PENDIENTE-DECISIÓN** (ver D-04). |
| T-CMP-013 | U | D-02 | Oferta con fecha de consulta muy antigua: ¿vigente? **PENDIENTE-DECISIÓN** (ver D-02). |
| T-CMP-014 | U | UI §3 | **Dado** un producto, **cuando** se resume para tarjeta, **entonces** devuelve precio mínimo conocido comparable y la cantidad de tiendas con oferta asociada (aprobada y vigente). |

---

## 7. Búsqueda y exploración (`Búsqueda`) — T-SRC

| ID | Nivel | Traza | Dado / Cuando / Entonces |
|---|---|---|---|
| T-SRC-001 | I | RF-01 | **Dado** P1 y P3, **cuando** se busca "teléfono", **entonces** aparece P1 y no P3. |
| T-SRC-002 | I | RF-01 | **Dado** P1, **cuando** se busca por palabras clave "x negro", **entonces** aparece P1. |
| T-SRC-003 | I | RF-01 | **Dado** P1, **cuando** se busca "TELEFONO" (mayúsculas, sin tilde), **entonces** aparece P1. *(Insensibilidad a tildes: propuesta razonable para español — confirmar.)* |
| T-SRC-004 | I | CA ("estado vacío comprensible") | **Dado** una búsqueda sin coincidencias, **entonces** se devuelve lista vacía con estado "sin resultados" (no error). |
| T-SRC-005 | I | — | **Dado** una consulta vacía o solo espacios, **entonces** no se ejecuta búsqueda completa del catálogo sin control (se rechaza con mensaje o se redirige a exploración — definir en UI). |
| T-SRC-006 | I | Integridad | **Dado** P4 desactivado, **cuando** se busca su nombre, **entonces** no aparece. |
| T-SRC-007 | I | RF-02, FLUJO-2 | **Dado** la categoría Electrodomésticos, **cuando** se explora, **entonces** se listan solo sus productos activos. |
| T-SRC-008 | I | RF-14 | **Dado** una categoría desactivada, **cuando** se intenta explorar, **entonces** responde "no disponible" y no lista productos. |
| T-SRC-009 | I | RNF-05, ARQ §6 | **Dado** que una tarea de extracción está en curso o una tienda externa no responde, **cuando** se busca, **entonces** la búsqueda responde solo desde la BD, sin solicitudes de red externas (verificado con red bloqueada en el test). |
| T-SRC-010 | I | Rendimiento | **Dado** muchos resultados, **entonces** se paginan (tamaño de página definido por API). |
| T-SRC-011 | I | UI §3 | **Dado** filtros u ordenamientos expuestos por la API, **entonces** cada uno filtra/ordena realmente (no hay parámetros declarados sin efecto). |
| T-SRC-012 | I | Seguridad | **Dado** una consulta con caracteres especiales o intento de inyección (`' OR 1=1 --`, `%`, `_`), **entonces** se trata como texto literal sin error. |
