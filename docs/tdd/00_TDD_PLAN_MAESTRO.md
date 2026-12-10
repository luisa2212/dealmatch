# DealMatch — Plan maestro TDD (Test Driven Development)

> **Base normativa (NO obsoleta):** `REQUIREMENTS.md`, `SYSTEM_ARCHITECTURE.md`, `USER_FLOWS.md`, `UI_UX_SPECIFICATION.md`, `VISUAL_BRIEF_MASCOT.md`.
> Este conjunto de documentos TDD **deriva** de ellos y no los reemplaza. Si un test contradice un documento base, gana el documento base y se corrige el test.
> Ningún archivo de este paquete contiene código: son especificaciones de pruebas que deben escribirse **antes** de la implementación.

---

## 1. Análisis de la idea y del objetivo

**Qué es DealMatch:** un comparador de precios para Panamá (moneda de referencia USD) que recopila, en segundo plano, ofertas de tiendas en línea, las asocia a un **producto canónico** y permite al usuario:

1. Encontrar productos (búsqueda por texto o por categoría).
2. Comparar las ofertas de distintas tiendas para el **mismo** producto.
3. Identificar la oferta **más económica comparable y vigente**, sin ocultar las demás.
4. Ver el **historial** de precios.
5. Ir a la tienda externa para comprar.
6. Guardar favoritos localmente (sin cuentas).

Un administrador mantiene tiendas, categorías, productos y **revisa coincidencias dudosas**, y supervisa las recopilaciones y sus errores.

**El valor del producto depende de la confianza en el dato.** Por eso los riesgos críticos que el TDD debe blindar primero son:

| Riesgo | Consecuencia si falla | Reglas que lo cubren |
|---|---|---|
| Comparar productos que no son el mismo (variantes incompatibles) | "Mejor precio" falso → pérdida de confianza | RN-3, RN-4, RNF-07, RF-08 |
| Presentar precios como tiempo real o sin fecha | Engaño al usuario | RN-5, RF-18, RNF-09 |
| Precio sin tienda / listado / fecha / moneda | Datos no trazables | RN-2, RNF-09 |
| Asumir que el precio publicado es costo final | Comparación injusta | RN-7 |
| Mostrar "agotado" cuando no se sabe | Información falsa | RN-8 |
| Una tienda caída tumba la recopilación o la búsqueda | Aplicación inutilizable | RNF-05, Arq. §6 |
| Cualquier cuenta Google obtiene privilegios de admin | Brecha de seguridad | USER_FLOWS §7 |
| Credenciales en el repositorio | Brecha de seguridad | RNF-08 |
| Extraer de sitios sin respetar sus condiciones | Riesgo legal | RNF-10 |

**Conclusión de diseño de pruebas:** el núcleo de dominio (precios, comparación, coincidencias, historial) se prueba primero y con la mayor densidad; la UI y E2E se construyen encima, verificando que la UI **no reinterpreta** las reglas sino que las muestra.

---

## 2. Reglas de trabajo TDD

1. **Rojo → Verde → Refactor.** Ningún código de producción se escribe sin un test que falle primero por la razón correcta.
2. **Un test = un comportamiento.** El nombre describe el comportamiento en español claro (p. ej. "no destaca mejor precio si la coincidencia está pendiente").
3. **Formato de escenario:** *Dado / Cuando / Entonces*.
4. **Trazabilidad obligatoria:** cada test cita al menos un ID de los documentos base (RF-xx, RNF-xx, RN-x, CA-x, FLUJO-x, UI-§x, ARQ-§x, VIS-x).
5. **Sin red externa en tests.** Las tiendas se simulan con fixtures HTML/JSON grabados (ARQ §6: el frontend no depende de tiendas externas; las pruebas tampoco).
6. **Tiempo controlado.** Toda prueba que dependa de "ahora" usa un reloj congelado (las fechas de consulta son centrales en RN-5).
7. **Dinero en decimal**, nunca coma flotante; toda cifra viaja con su moneda.
8. **Tests de decisiones pendientes** existen desde el día 1 marcados como `PENDIENTE-DECISIÓN` (ver §8). No se implementan hasta que el equipo decida; no se inventa la regla.
9. **No se crean tests (ni funcionalidades) fuera de alcance**: no hay cuentas de comprador, no hay modo oscuro, no hay sincronización de favoritos (USER_FLOWS §5, §7; UI §10).

### Convención de IDs

`T-<MÓDULO>-<NNN>` — módulos: `CAT` catálogo, `STO` tiendas, `OFF` ofertas y precios, `CMP` comparación, `MAT` coincidencias, `HIS` historial, `SRC` búsqueda, `EXT` extracción, `JOB` tareas programadas, `OBS` observabilidad, `ADM` administración, `AUT` autenticación admin, `API` contrato REST, `FE` frontend, `FAV` favoritos, `RSP` responsive, `E2E` flujos, `NFR` no funcionales, `ARQ` arquitectura, `VIS` identidad visual.

### Niveles

| Nivel | Alcance | Proporción objetivo |
|---|---|---|
| U — Unitario | Reglas de dominio puras (sin BD) | ~55 % |
| I — Integración | Servicios + BD PostgreSQL, tareas, extractores con fixtures | ~25 % |
| C — Contrato API | Endpoints DRF: forma, códigos, permisos | ~10 % |
| F — Componente frontend | Componentes/vistas Vue aislados | (incluido en U/I del frontend) |
| E — E2E | Flujos de usuario completos en navegador | ~5–10 % |
| M — Manual/Revisión | Identidad visual, cumplimiento legal | lista de verificación |

---

## 3. Herramientas propuestas (PROPUESTA — no está en los documentos base)

Los documentos confirman Django, DRF, PostgreSQL, Celery, Redis, Vue 3, Vuetify 3, Playwright (para extracción), Scrapy + BeautifulSoup y Docker Compose. **No definen herramientas de prueba.** Se propone, sujeto a aprobación:

| Capa | Propuesta | Motivo |
|---|---|---|
| Backend | pytest + pytest-django | Estándar en Django |
| Datos de prueba | factorías de modelos (p. ej. factory_boy) | Constructores legibles |
| Reloj | congelador de tiempo (p. ej. freezegun / time-machine) | RN-5, RF-18 |
| HTTP simulado | respuestas grabadas (fixtures HTML por tienda) | Sin red |
| Celery | modo eager en tests de integración | Ejecución determinista |
| Frontend | Vitest + Vue Test Utils | Ecosistema Vue 3 |
| E2E | Playwright Test | Ya está en el stack |
| Arquitectura | reglas de dependencias entre módulos (p. ej. import-linter) | RNF-03, RNF-04 |
| Secretos | escáner de secretos en CI | RNF-08 |
| Accesibilidad/responsive | Playwright con viewports | RNF-01 |

---

## 4. Orden de construcción (iteraciones guiadas por tests)

Cada iteración termina con todos sus tests en verde y sin romper anteriores.

| # | Iteración | Archivos de tests | Requisitos que habilita |
|---|---|---|---|
| 0 | Esqueleto: repo, Compose, settings por entorno, CI ejecutando tests | 07 (NFR/ARQ) | RNF-03, RNF-08 |
| 1 | Catálogo: categorías, marcas, productos canónicos, especificaciones | 02 (CAT) | RF-02, RF-14, §4 categorías |
| 2 | Tiendas y configuración de fuentes | 02 (STO) | RF-13, RNF-10 |
| 3 | Ofertas y precios (invariantes de precio) | 02 (OFF) | RN-2, RN-7, RN-8, RNF-09, RF-18 |
| 4 | Historial de precios | 02 (HIS) | RF-10, RF-11 |
| 5 | Coincidencias de productos | 02 (MAT) | RN-3, RN-4, RNF-07, RF-15 |
| 6 | Comparación y "Mejor precio" | 02 (CMP) | RF-08, RN-3, RN-7 |
| 7 | Búsqueda y exploración | 02 (SRC) + 03 | RF-01, RF-02, RF-03, RF-04 |
| 8 | API REST pública | 03 | RF-01…RF-11, RF-18 |
| 9 | Extracción (adaptadores + normalización) | 04 (EXT) | RF-17, RNF-05, RNF-06, RNF-10 |
| 10 | Tareas programadas y observabilidad | 04 (JOB, OBS) | RF-16, RF-17, RNF-06 |
| 11 | Administración + autenticación Google con lista blanca | 03 (ADM, AUT) | RF-13…RF-16 |
| 12 | Frontend: componentes, vistas, estados | 05 | RF-03…RF-12, UI §2–§10 |
| 13 | Favoritos locales | 05 (FAV) | RF-12 |
| 14 | Responsive, idioma y tema | 05 (RSP) | RNF-01, RNF-02 |
| 15 | E2E de flujos | 06 | USER_FLOWS 1–7 |
| 16 | Identidad visual (mascota/logo) | 08 | VISUAL_BRIEF |

---

## 5. Datos de prueba canónicos (fixtures compartidos)

> Datos **ficticios** solo para pruebas. Nombres de tiendas genéricos para no depender de comercios reales.

**Tiendas:** `Tienda A` (activa, extracción permitida, HTML estático), `Tienda B` (activa, requiere JavaScript, permitida), `Tienda C` (activa, falla siempre en el fixture), `Tienda D` (inactiva), `Tienda E` (extracción **no permitida** por sus condiciones).

**Categorías:** las 5 iniciales de REQUIREMENTS §4 + una categoría desactivada `Categoría inactiva`.

**Productos canónicos:**
- `P1` Teléfono X 128 GB Negro (Tecnología y electrónica)
- `P2` Teléfono X 256 GB Negro (variante incompatible con P1)
- `P3` Licuadora Y 600 W (Electrodomésticos)
- `P4` Producto desactivado
- `P5` Producto sin imagen y sin especificaciones

**Ofertas de P1:** A = 799.00 USD (consultada hace 2 h, disponible), B = 779.00 USD (consultada hace 1 día, disponibilidad desconocida), C = 749.00 USD **coincidencia pendiente**, D = 700.00 USD **tienda inactiva**.
→ Resultado esperado de "Mejor precio" para P1: **Tienda B, 779.00 USD**.

**Oferta con envío claro:** P3 en A = 50.00 + envío 10.00 declarado; P3 en B = 55.00 envío no informado → solo se compara precio publicado salvo que ambas fuentes informen de forma comparable (RN-7).

---

## 6. Definición de Terminado (DoD) por historia

- [ ] Tests escritos antes del código, vistos fallar.
- [ ] Todos los tests del módulo y anteriores en verde.
- [ ] Cada test referenciado en la matriz de trazabilidad (`01_MATRIZ_TRAZABILIDAD.md`).
- [ ] Sin dependencias de red en la suite.
- [ ] Sin secretos en el repositorio (escáner en verde).
- [ ] Reglas de arquitectura en verde (módulos no se acoplan indebidamente).
- [ ] Mensajes de UI en español, sin detalles técnicos.
- [ ] Estados de interfaz (cargando, datos, vacío, error recuperable, desactualizado) cubiertos cuando la vista carga datos.

---

## 7. Índice del paquete

| Archivo | Contenido |
|---|---|
| `00_TDD_PLAN_MAESTRO.md` | Este documento |
| `01_MATRIZ_TRAZABILIDAD.md` | Requisito → tests |
| `02_TESTS_DOMINIO_BACKEND.md` | Catálogo, tiendas, ofertas, historial, coincidencias, comparación, búsqueda |
| `03_TESTS_API_ADMIN_AUTH.md` | Contrato REST, administración, autenticación |
| `04_TESTS_EXTRACCION_TAREAS_OBS.md` | Extractores, Celery, observabilidad, cumplimiento |
| `05_TESTS_FRONTEND.md` | Componentes, vistas, estados, favoritos, responsive, idioma |
| `06_TESTS_E2E_FLUJOS.md` | Flujos de usuario 1–7 |
| `07_TESTS_NO_FUNCIONALES_ARQUITECTURA.md` | RNF, seguridad, arquitectura modular |
| `08_ACEPTACION_IDENTIDAD_VISUAL.md` | Mascota y logotipo |
| `09_DECISIONES_PENDIENTES.md` | Tests bloqueados por decisiones abiertas |

---

## 8. Decisiones pendientes que afectan tests

Ver `09_DECISIONES_PENDIENTES.md`. Resumen: frecuencia de actualización, umbral de "desactualizado", criterio de empate de precios, elegibilidad de ofertas "agotadas" para "Mejor precio", manejo de monedas distintas a USD, mecanismo exacto de Google OAuth y lista de correos, método de búsqueda avanzada, estrategia de despliegue.
