# 05 — Tests de frontend (Vue 3 + Vuetify 3)

> Base: UI_UX_SPECIFICATION.md §1–§10; REQUIREMENTS RF-03…RF-12, RF-18, RNF-01, RNF-02; USER_FLOWS §1–§5.
> Nivel **F** (componente/vista aislada, con API simulada). Ningún test de frontend llama a la API real ni a tiendas externas.

---

## 1. Inicio (UI §2) — T-FE-0xx

| ID | Traza | Dado / Cuando / Entonces |
|---|---|---|
| T-FE-001 | UI §2, VIS | **Cuando** se renderiza Inicio, **entonces** el encabezado muestra el logotipo DealMatch con texto alternativo "DealMatch". |
| T-FE-002 | UI §2 | **Entonces** hay un buscador prominente con etiqueta accesible en español. |
| T-FE-003 | UI §2 | **Entonces** hay acceso visible a categorías (cargadas desde la API, no codificadas). |
| T-FE-004 | UI §2 | **Entonces** hay acceso a Favoritos. |
| T-FE-005 | UI §2 | **Dado** ofertas recientes con fecha confiable, **entonces** se muestra la sección "ofertas recientes" con tarjetas. |
| T-FE-006 | UI §2 | **Dado** que no hay ofertas con fecha confiable, **entonces** la sección "recientes" no se muestra (o muestra estado vacío), nunca etiqueta como recientes datos sin fecha. |

## 2. Tarjeta de producto (RF-03, RF-04, UI §3) — T-FE-02x

| ID | Traza | Dado / Cuando / Entonces |
|---|---|---|
| T-FE-020 | RF-04 | **Entonces** la tarjeta muestra imagen, nombre y precio con moneda. |
| T-FE-021 | UI §3 | **Dado** marca/modelo, **entonces** se muestran; **dado** ausentes, **entonces** no se muestra un texto vacío ni "undefined/null". |
| T-FE-022 | UI §3 | **Dado** cantidad de tiendas > 0, **entonces** se muestra ("3 tiendas"; singular/plural correctos). |
| T-FE-023 | UI §3 | **Dado** indicador de mejor precio aplicable, **entonces** se muestra la etiqueta. |
| T-FE-024 | UI §3 | **Entonces** la tarjeta enlaza al detalle del producto. |
| T-FE-025 | RF-04 | **Dado** producto sin imagen, **entonces** se muestra imagen sustituta, sin icono roto. |
| T-FE-026 | RF-04 | **Dado** producto sin precio disponible, **entonces** muestra "Precio no disponible" (no "$0.00"). |
| T-FE-027 | RF-12, UI §5 | **Entonces** la tarjeta tiene acción agregar/quitar favorito con estado visual y etiqueta accesible. |
| T-FE-028 | Formato | **Dado** 1299.9 USD, **entonces** se muestra con formato monetario consistente (p. ej. "$1,299.90" o "US$1,299.90" — fijar convención). |

## 3. Resultados y exploración (UI §3, FLUJO-1, FLUJO-2) — T-FE-04x

| ID | Traza | Dado / Cuando / Entonces |
|---|---|---|
| T-FE-040 | FLUJO-1 | **Cuando** el usuario envía una búsqueda, **entonces** navega a resultados con la consulta en la URL (compartible y recargable). |
| T-FE-041 | RF-03 | **Dado** resultados, **entonces** se presentan como tarjetas. |
| T-FE-042 | UI §3 | **Entonces** solo se muestran filtros/ordenamientos que la API soporta (lista provista por configuración/API); ningún control inerte. |
| T-FE-043 | FLUJO-2 | **Cuando** se selecciona una categoría, **entonces** se muestran sus productos y el nombre de la categoría. |
| T-FE-044 | Paginación | **Dado** más de una página, **entonces** se puede navegar a la siguiente sin perder la consulta. |

## 4. Detalle de producto (RF-05…RF-09, RF-11, RF-18, UI §4) — T-FE-06x

| ID | Traza | Dado / Cuando / Entonces |
|---|---|---|
| T-FE-060 | RF-06 | **Entonces** muestra imagen principal, nombre, descripción y especificaciones. |
| T-FE-061 | UI §4 | **Dado** varias imágenes, **entonces** hay galería; **dado** una sola, **entonces** no se muestra control de galería. |
| T-FE-062 | RF-06 | **Dado** sin especificaciones, **entonces** la sección se oculta o indica "No hay especificaciones disponibles". |
| T-FE-063 | RF-07, UI §4 | **Entonces** cada oferta muestra nombre de tienda (logo si existe), precio, disponibilidad, fecha de última consulta y enlace "Visitar tienda". |
| T-FE-064 | RF-08, UI §4 | **Dado** la oferta marcada mejor precio, **entonces** tiene la etiqueta visible exacta **"Mejor precio"**; ninguna otra la tiene. |
| T-FE-065 | CA | **Entonces** las demás ofertas siguen visibles (no se ocultan ni colapsan por defecto). |
| T-FE-066 | RN-5, RF-18 | **Entonces** la fecha de consulta se muestra en formato comprensible en español (p. ej. "Consultado el 10 dic 2026, 9:40 a. m."); no aparece el texto "tiempo real" ni "actualizado ahora" engañoso. |
| T-FE-067 | RN-8 | **Dado** disponibilidad `no_confirmado`, **entonces** el texto es "Disponibilidad no confirmada", nunca "Agotado". |
| T-FE-068 | RN-7 | **Dado** precio sin cargos informados, **entonces** se indica que el precio publicado puede no incluir envío/impuestos. |
| T-FE-069 | RF-09, RN-6 | **Entonces** "Visitar tienda" apunta a la URL externa y abre en pestaña nueva con protección de origen (`noopener`/`noreferrer` — propuesta). |
| T-FE-070 | RF-11, UI §4 | **Entonces** existe una sección de historial claramente titulada. |
| T-FE-071 | UI §6 | **Dado** historial de 2 tiendas, **entonces** cada serie/registro se identifica con su tienda (leyenda o etiqueta). |
| T-FE-072 | UI §6 | **Dado** huecos de fechas, **entonces** el gráfico no dibuja una línea plana continua que sugiera precio constante (huecos visibles o puntos discretos). |
| T-FE-073 | UI §6 | **Entonces** el historial también es accesible como lista/tabla de fechas y valores (no solo gráfico). |
| T-FE-074 | UI §5 | **Entonces** el detalle tiene acción agregar/quitar favorito. |

## 5. Estados de interfaz (UI §8) — T-FE-08x

Aplicar a **cada** vista que carga datos: Inicio, Resultados, Categoría, Detalle, Historial, Favoritos.

| ID | Traza | Dado / Cuando / Entonces |
|---|---|---|
| T-FE-080 | UI §8 | **Dado** la solicitud en curso, **entonces** se muestra estado "Cargando". |
| T-FE-081 | UI §8 | **Dado** datos, **entonces** se muestran. |
| T-FE-082 | UI §8, CA | **Dado** lista vacía, **entonces** mensaje "sin resultados" comprensible con sugerencia (p. ej. explorar categorías). |
| T-FE-083 | UI §8 | **Dado** error de red/5xx, **entonces** mensaje recuperable con acción "Reintentar" que repite la solicitud. |
| T-FE-084 | UI §8 | **Dado** datos marcados como desactualizados o no disponibles, **entonces** aviso visible (umbral según D-02). |
| T-FE-085 | UI §8 | **Entonces** ningún mensaje de error muestra códigos internos, trazas, JSON crudo ni nombres de endpoints. |

## 6. Favoritos (RF-12, UI §5, USER_FLOWS §5) — T-FAV

| ID | Traza | Dado / Cuando / Entonces |
|---|---|---|
| T-FAV-001 | RF-12 | **Cuando** se marca un producto como favorito, **entonces** queda guardado en el almacenamiento local del navegador. |
| T-FAV-002 | RF-12 | **Cuando** se desmarca, **entonces** se elimina del almacenamiento local. |
| T-FAV-003 | CA | **Dado** favoritos guardados, **cuando** se recarga la página, **entonces** persisten. |
| T-FAV-004 | USER_FLOWS §5 | **Entonces** no se requiere cuenta ni se hace llamada al servidor para guardar/quitar. |
| T-FAV-005 | UI §5 | **Cuando** se abre la página de Favoritos, **entonces** lista los productos guardados con datos actuales desde la API. |
| T-FAV-006 | UI §5 | **Dado** un favorito cuyo producto está inactivo o ya no existe, **entonces** se muestra un estado apropiado ("Este producto ya no está disponible") con opción de quitarlo; la vista no se rompe. |
| T-FAV-007 | Robustez | **Dado** almacenamiento local con contenido corrupto o de formato antiguo, **entonces** la app no falla y reinicia la lista de forma segura. |
| T-FAV-008 | Robustez | **Dado** almacenamiento local no disponible (modo privado/bloqueado), **entonces** se informa que los favoritos no pueden guardarse en este navegador, sin error técnico. |
| T-FAV-009 | Integridad | **Dado** el mismo producto marcado dos veces, **entonces** aparece una sola vez. |
| T-FAV-010 | UI §5 | **Dado** cero favoritos, **entonces** estado vacío comprensible. |
| T-FAV-011 | Consistencia | **Dado** un favorito marcado desde la tarjeta, **entonces** el detalle lo muestra marcado y viceversa (estado compartido). |
| T-FAV-012 | Privacidad | **Entonces** se guarda solo el identificador (y opcionalmente fecha de alta), no datos personales. |

## 7. Responsive, idioma y tema (RNF-01, RNF-02, UI §9–§10) — T-RSP

> Viewports de referencia (*propuesta*): móvil 375×812, tableta 768×1024, escritorio 1440×900.

| ID | Traza | Dado / Cuando / Entonces |
|---|---|---|
| T-RSP-001 | UI §4, §9 | **Dado** escritorio, **entonces** en Detalle la comparativa de tiendas está al lado (columna lateral) de la información del producto. |
| T-RSP-002 | UI §4, §9 | **Dado** móvil, **entonces** una sola columna y la comparativa aparece **debajo** de la información principal. |
| T-RSP-003 | UI §9 | **Dado** tableta, **entonces** las columnas se reorganizan sin superposición ni recortes. |
| T-RSP-004 | UI §9 | **Dado** cualquier viewport y cualquier página general, **entonces** no hay scroll horizontal (ancho del documento ≤ ancho de la ventana). |
| T-RSP-005 | UI §9 | **Dado** móvil, **entonces** la tabla de ofertas se transforma en tarjetas apiladas. |
| T-RSP-006 | UI §4 | **Dado** móvil, **entonces** los controles interactivos tienen área táctil mínima cómoda (≥ 44×44 px — *propuesta*, referencia de accesibilidad). |
| T-RSP-007 | UI §9 | **Dado** móvil, **entonces** la navegación es compacta (menú colapsado). |
| T-RSP-008 | RNF-02, UI §10 | **Entonces** todos los textos de interfaz están en español (sin cadenas en inglés visibles; verificación por catálogo de textos). |
| T-RSP-009 | RNF-02, UI §10 | **Entonces** el tema es claro; no existe selector de modo oscuro y la preferencia oscura del sistema no cambia el tema. |
| T-RSP-010 | RNF-02 | **Entonces** el documento declara idioma `es`. |
