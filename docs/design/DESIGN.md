# DESIGN.md — Sistema de diseño de DealMatch

> **Estado:** propuesta v1 (10 dic 2026). Documento de diseño, no de implementación.
> **Jerarquía de fuentes:** `REQUIREMENTS.md`, `SYSTEM_ARCHITECTURE.md`, `USER_FLOWS.md`, `UI_UX_SPECIFICATION.md` y `VISUAL_BRIEF_MASCOT.md` mandan. Si este documento los contradice, se corrige este documento. La suite TDD (`docs/tdd/`) verifica el comportamiento; este archivo define cómo se ve y cómo se lee.
> **Marcado:** todo lo que no sale literalmente de los documentos base va marcado *propuesta*. Lo que depende de una decisión abierta cita su `D-xx` de `09_DECISIONES_PENDIENTES.md`.
> **Método:** skills *frontend-design* (plan → revisión contra el brief → revisión de clichés) y *theme-factory* (catálogo de 10 temas evaluado; se crea un tema propio porque ninguno cumple el brief, ver §2).

---

## 1. Qué estamos diseñando

| Pregunta | Respuesta (fundada en los documentos base) |
|---|---|
| **Sujeto** | Un comparador de precios para Panamá, en USD, que reúne ofertas de varias tiendas y destaca el precio más económico entre ofertas comparables (RF-08, RN-1, RN-3). |
| **Audiencia** | Compradores en Panamá que buscan tecnología, computadoras, electrodomésticos, hogar y belleza (REQUIREMENTS §4). Uso frecuente en móvil (RNF-01). Un grupo pequeño de administradores autorizados (USER_FLOWS §7). |
| **Trabajo principal de la interfaz** | Que el usuario confíe en el precio que ve: saber **qué tienda**, **cuándo se consultó** (RN-5, RF-18), **si es comparable** (RN-3, RNF-07) y **qué no se sabe** (RN-7 envío, RN-8 disponibilidad). |
| **Personalidad** | La del topo del brief: curioso, con lentes grandes y lupa, amable, inteligente, "profesional, no infantil en exceso", estética de libro ilustrado clásico, cálida y artesanal (VISUAL_BRIEF). |

**Idea de diseño en una frase:** *DealMatch es un topo que escarba entre tiendas y te trae el dato con su fecha.* La interfaz es tranquila como una página de libro; la única cosa que brilla es la **lente** que señala el mejor precio.

---

## 2. Selección del tema (skill *theme-factory*)

Se evaluaron los 10 temas del catálogo `theme-showcase.pdf` contra el brief:

| Tema | Encaje | Motivo |
|---|---|---|
| Golden Hour | Parcial | Calidez y "productos artesanales" encajan con el topo, pero su mostaza `#f4a900` no alcanza contraste de texto sobre blanco y su terracota es el acento más repetido en diseños generados. |
| Forest Canopy | Parcial | Tonos de tierra y bosque coherentes con la madriguera; le falta el marrón cálido del topo y no tiene un color de "hallazgo". |
| Botanical Garden | Parcial | Verde y caléndula frescos; serif de cabecera correcta. Terracota de nuevo y paleta demasiado "jardín". |
| Ocean Depths, Arctic Frost, Modern Minimalist, Tech Innovation | No | Fríos o tecnológicos; contradicen "cálido, atemporal, artesanal". |
| Sunset Boulevard, Desert Rose, Midnight Galaxy | No | Lifestyle, moda o lujo; no transmiten confianza en un dato de precio. |

**Decisión:** tema propio **"Madriguera"** (la regla *Create your own theme* de theme-factory), que toma de Forest Canopy el verde de confianza y de Golden Hour la calidez, y corrige ambos para contraste AA y para evitar los clichés señalados por *frontend-design*. El usuario delegó la elección; si se prefiere un tema del catálogo tal cual, este documento solo cambia en §3 y §4.

---

## 3. Color

### 3.1 Paleta base (6 colores con nombre)

| Token | Hex | Rol | Inspiración |
|---|---|---|---|
| `tinta` | `#2E221C` | Texto principal, contorno del logotipo y de la mascota | La línea a mano del libro ilustrado (contorno visible, no negro puro) |
| `pelaje` | `#6F5444` | Texto secundario, metadatos (fecha de consulta, marca/modelo), bordes de campos | El pelaje marrón del topo |
| `tierra` | `#F1ECE4` | Fondo de página | La tierra clara de la madriguera |
| `papel` | `#FFFFFF` | Superficies: tarjetas, panel de ofertas, campos | La hoja del libro |
| `musgo` | `#24694A` | Acción principal y confirmaciones; texto de "Mejor precio" | Confianza, "esto está verificado" |
| `laton` | `#B07D22` | **Solo** la lente del mejor precio, el foco del teclado y la lupa de la mascota (nunca texto) | El aro metálico de los lentes y la lupa |

### 3.2 Colores funcionales

| Token | Hex | Uso |
|---|---|---|
| `laton-oscuro` | `#7A5410` | Texto de aviso: "Precio desactualizado", "Disponibilidad no confirmada" |
| `laton-claro` | `#F7EBD3` | Fondo de avisos de desactualización |
| `musgo-claro` | `#E3EFE7` | Fondo de la fila con "Mejor precio" |
| `error` | `#A8321F` | Errores recuperables, validación en administración |
| `error-claro` | `#F8E4DF` | Fondo de mensaje de error |
| `enlace` | `#1E5785` | Enlaces de texto (subrayados) |
| `borde` | `#DCD3C7` | Separadores decorativos (no para delimitar campos) |

### 3.3 Contraste medido (WCAG 2.x)

Calculado sobre los hex de esta tabla:

| Par | Ratio | Uso permitido |
|---|---|---|
| `tinta` / `papel` | 15.42 | Texto en cualquier tamaño |
| `tinta` / `tierra` | 13.11 | Texto en cualquier tamaño |
| `pelaje` / `papel` | 6.94 | Texto secundario (AA) |
| `pelaje` / `tierra` | 5.90 | Texto secundario (AA) |
| `musgo` / `papel` | 6.57 | Texto y botón principal (blanco sobre musgo: 6.57) |
| `musgo` / `musgo-claro` | 5.56 | Texto "Mejor precio" en su fila |
| `laton-oscuro` / `laton-claro` | 5.73 | Texto de aviso |
| `error` / `error-claro` | 5.46 | Texto de error |
| `enlace` / `papel` | 7.62 | Enlaces |
| `laton` / `papel` | 3.62 | **No texto.** Válido para aro de la lente y anillo de foco (≥ 3:1, componente no textual) |
| `laton` / `tierra` | 3.08 | Anillo de foco sobre fondo de página (≥ 3:1) |
| `borde` / `papel` | 1.48 | **Solo decoración.** Los campos usan `pelaje` como borde |

**Reglas de color**
1. El color nunca es la única señal. "Mejor precio" lleva texto; la disponibilidad lleva texto; las series del historial llevan marcador y etiqueta (T-FE accesibilidad, UI §6).
2. `laton` aparece en pantalla en **un solo lugar por vista de producto**: la lente del mejor precio. Si aparece en más sitios, deja de significar "lo encontré".
3. Sin degradados, sin sombras de color, sin modo oscuro (RNF-02, UI §10: solo modo claro en el MVP).

### 3.4 Colores de series del historial (*propuesta*)

Una serie por tienda (UI §6). Cada serie combina color + forma de marcador + etiqueta directa al final de la línea, para que se distingan sin color:

| Serie | Color | Marcador |
|---|---|---|
| 1 | `musgo` `#24694A` | círculo |
| 2 | `enlace` `#1E5785` | cuadrado |
| 3 | `laton-oscuro` `#7A5410` | triángulo |
| 4 | `pelaje` `#6F5444` | rombo |
| 5+ | `tinta` `#2E221C` con línea discontinua | cruz |

---

## 4. Tipografía

### 4.1 Familias

| Rol | Familia | Por qué esta |
|---|---|---|
| Logotipo, títulos de página, nombre de producto en detalle, precio destacado | **Literata** (serif de texto editorial, variable, licencia OFL) | Fue diseñada para libros; da el "encanto clásico" y la "claridad de dibujo" del brief sin imitar a ningún autor. Sus cifras tienen presencia para el precio grande. |
| Todo lo demás: interfaz, tarjetas, tablas, administración | **Source Sans 3** (sans humanista, variable, licencia OFL) | Muy legible en tamaño pequeño, buen soporte de acentos y "ñ", y **cifras tabulares** (`font-variant-numeric: tabular-nums`) para alinear precios y fechas en columnas. |

Las dos familias son claramente distintas (serif de libro + sans humanista), como pide *frontend-design*. No hay tercera familia ni monoespaciada para datos.

**Autoalojadas** dentro del repositorio (sin CDN), coherente con no depender de servicios externos en tiempo de ejecución (*propuesta*).

### 4.2 Escala (*propuesta*, proporción 1.25 sobre 16 px)

| Token | Tamaño / interlineado | Familia y peso | Uso |
|---|---|---|---|
| `t-display` | 39 / 44 px | Literata 600 | Titular del Inicio (solo escritorio) |
| `t-h1` | 31 / 38 px | Literata 600 | Título de página, nombre de producto en detalle |
| `t-h2` | 25 / 32 px | Literata 500 | Secciones: "Precios en tiendas", "Historial de precios" |
| `t-precio-xl` | 31 / 36 px | Literata 600, cifras tabulares | Precio mínimo en el detalle |
| `t-h3` | 20 / 28 px | Source Sans 3 600 | Nombre de producto en tarjeta, nombre de tienda |
| `t-cuerpo` | 16 / 26 px | Source Sans 3 400 | Descripción, texto general |
| `t-precio` | 20 / 24 px | Source Sans 3 700, cifras tabulares | Precio en tarjeta y en fila de oferta |
| `t-meta` | 14 / 20 px | Source Sans 3 400, color `pelaje` | Fecha de consulta, marca/modelo, número de tiendas |
| `t-mini` | 13 / 18 px | Source Sans 3 600 | Etiquetas de estado ("Mejor precio", "Desactualizado") |

En móvil, `t-display` no se usa y `t-h1` baja a 25 / 32 px.

### 4.3 Reglas tipográficas

1. **Sentence case siempre.** Nada en mayúsculas sostenidas, tampoco etiquetas ("Mejor precio", no "MEJOR PRECIO").
2. Sin etiquetas decorativas sobre los títulos. Un título se basta.
3. No se resalta una sola palabra de un titular con otro color, cursiva o negrita.
4. Medida de línea ≤ 70 caracteres en descripciones y especificaciones.
5. Precios y fechas siempre con cifras tabulares; en listas de ofertas, precios alineados a la derecha.
6. Formato de precio: `$1,249.00` en los ejemplos, **provisional hasta D-13** (`$` vs `US$`). Siempre dos decimales; nunca se omite la moneda (RNF-09).
7. Formato de fecha de consulta: "Consultado el 9 dic 2026, 14:20" (hora local de Panamá, *propuesta*). Si es del mismo día: "Consultado hoy, 14:20". Nunca "ahora", "en vivo" ni "en tiempo real" (RN-5).

---

## 5. Espaciado, forma y elevación

### 5.1 Espaciado (*propuesta*, base 4 px)

`s-1` 4 · `s-2` 8 · `s-3` 12 · `s-4` 16 · `s-5` 24 · `s-6` 32 · `s-7` 48 · `s-8` 64 px.
Márgenes de página: 16 px móvil, 24 px tableta, 32 px escritorio. Ancho máximo de contenido: 1200 px.

### 5.2 Radios según jerarquía (no un radio único)

| Elemento | Radio | Razón |
|---|---|---|
| Buscador y botones | 8 px | Controles: amables pero precisos |
| Tarjeta de producto | 12 px | Objeto que se toma: más blando |
| Panel de ofertas | 4 px | Es un documento de datos, se lee como una ficha |
| Etiquetas de estado | 999 px (píldora) | Se distinguen de los botones |
| Lente de "Mejor precio" | Círculo | Es la lente; su forma es su significado |
| Imagen de producto | 8 px | — |

### 5.3 Elevación

No se usan sombras genéricas. Las superficies se separan por **contraste de fondo** (`papel` sobre `tierra`) y, cuando hace falta, por un borde `borde` de 1 px. Única sombra permitida: el menú desplegable y el diálogo de confirmación de administración (`0 8px 24px rgba(46,34,28,.18)`, tinta translúcida).

### 5.4 Línea dibujada

Eco del "contorno visible pero no pesado" del brief: los separadores de sección principales usan una línea de 1.5 px en `tinta` con extremos redondeados, que el logotipo también usa. Los separadores menores usan `borde`. Ningún otro adorno.

---

## 6. El elemento memorable: la lente

Se gasta toda la audacia en un solo lugar (*frontend-design*: "Spend your boldness in one place").

**La lente** es un aro circular de 2 px en `laton` con un pequeño mango a 45°, la misma lupa que sostiene la mascota. Se usa para una sola cosa: **marcar el mejor precio comparable**.

```
 Tarjeta (resultados)                 Fila de oferta (detalle)
 ┌───────────────────────┐            ┌──────────────────────────────────────────┐
 │  [imagen]             │            │ (◯╲) Mejor precio                         │
 │  Laptop Ejemplo 14"   │            │ Tienda A                      $1,249.00  │
 │  Marca X, modelo Y    │            │ Disponible según la tienda               │
 │                       │            │ Consultado hoy, 14:20     [Ir a la tienda]│
 │  (◯╲) $1,249.00       │            └──────────────────────────────────────────┘
 │  desde, en 4 tiendas  │
 └───────────────────────┘
```
*(Ejemplo ilustrativo: nombres y precios ficticios.)*

Reglas de la lente:
1. **Siempre con texto** "Mejor precio" en la fila de oferta; en la tarjeta, la lente tiene `aria-label="Mejor precio entre 4 tiendas"`.
2. Aparece **solo** cuando el backend lo marca como mejor precio comparable (RN-3, RNF-07). La interfaz nunca calcula ni infiere el mejor precio (T-CMP, T-FE-06x).
3. No aparece si hay una sola oferta mientras **D-10** esté abierta, ni con ofertas agotadas mientras **D-04** esté abierta, ni con ofertas fuera del umbral de vigencia (**D-02**).
4. Empates: **D-03** pendiente. Hasta decidir, el diseño soporta varias lentes en la misma lista sin romperse.
5. La fila marcada **no se mueve ni oculta las demás** (criterio general: "sin ocultar las demás"); solo cambia su fondo a `musgo-claro`.
6. Momento de movimiento único del producto: al cargar el detalle, el aro de la lente se dibuja una vez (trazo de 0 a 100 % en 400 ms). Con `prefers-reduced-motion`, aparece ya dibujado.

---

## 7. Mascota y logotipo en la interfaz

Los entregables y criterios los define `VISUAL_BRIEF_MASCOT.md`; aquí solo su uso en pantalla (ver también `08_ACEPTACION_IDENTIDAD_VISUAL.md`).

| Lugar | Versión | Tamaño (*propuesta*) |
|---|---|---|
| Encabezado escritorio | Logotipo horizontal (topo + "DealMatch" en Literata 600, `tinta`) | 32 px de alto |
| Encabezado móvil | Versión compacta | 28 px de alto |
| Favicón / icono | Cara del topo con lentes | 16, 32, 180, 512 px |
| Inicio, junto al buscador | Mascota principal a color, saliendo de la línea de tierra | 120–160 px |
| Estados vacíos y de error | Mascota monocroma (`pelaje`), 96 px, una pose por estado | 96 px |
| Panel administrativo | Solo logotipo compacto; sin mascota en contenido | — |

Reglas:
1. La mascota acompaña, nunca bloquea: no tapa el buscador, precios ni botones.
2. Una sola aparición de la mascota por pantalla.
3. Siempre con `alt` descriptivo o `alt=""` si es decorativa junto a un texto que ya lo dice.
4. Colores de la mascota: pelaje `#6F5444`, contorno `#2E221C`, lentes y lupa `#B07D22`, hocico y manos en un rosado tierra `#D9A79A` (*propuesta*, solo para la ilustración). No se crean más colores de interfaz a partir de ella.

---

## 8. Plan de diseño por página (ASCII)

Alineación general: **texto alineado a la izquierda**; precios alineados a la derecha en listas; solo el bloque del buscador del Inicio va centrado en móvil.

### 8.1 Inicio (UI §2)

Lo más característico del mundo del producto es **buscar**. El hero es el buscador con el topo asomando desde la línea de tierra; sin cifras grandes ni degradados.

```
Escritorio
┌──────────────────────────────────────────────────────────────────────┐
│ [logo DealMatch]                      Categorías   Favoritos (3)     │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  Compara precios de tiendas en Panamá                    (topo con   │
│  ┌──────────────────────────────────────────────┐ [Buscar]  lupa)    │
│  │ Busca un producto, una marca o un modelo     │                    │
│  └──────────────────────────────────────────────┘                    │
│ ~~~~~~~~~~~~~~~~~~~~~~ línea de tierra (trazo a mano) ~~~~~~~~~~~~~~ │
│                                                                      │
│  Explora por categoría                                               │
│  [Tecnología y electrónica] [Computadoras y accesorios]              │
│  [Electrodomésticos] [Hogar y muebles] [Belleza y cuidado personal]  │
│                                                                      │
│  Ofertas recientes                                                   │
│  Precios consultados en las últimas horas                            │
│  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐                                 │
│  │tarj. │ │tarj. │ │tarj. │ │tarj. │                                 │
│  └──────┘ └──────┘ └──────┘ └──────┘                                 │
└──────────────────────────────────────────────────────────────────────┘
```
- Las categorías salen de datos (REQUIREMENTS §4); los chips no están fijos en código.
- "Ofertas recientes" **no se muestra** si no hay fecha de consulta confiable (UI §2). El subtítulo refleja el periodo real (depende de D-01/D-02).

```
Móvil (375 px)
┌───────────────────────────┐
│ [logo]          [♡ 3] [☰] │
├───────────────────────────┤
│        (topo)             │
│ Compara precios de        │
│ tiendas en Panamá         │
│ ┌───────────────────────┐ │
│ │ Busca un producto     │ │
│ └───────────────────────┘ │
│ [        Buscar         ] │
│ ~~~~~~~~~~~~~~~~~~~~~~~~~ │
│ Explora por categoría     │
│ [chip][chip][chip] ⇢      │  ← carrusel de chips con desplazamiento propio,
│ Ofertas recientes         │    no scroll horizontal de página
│ ┌───────────────────────┐ │
│ │ tarjeta horizontal    │ │
│ └───────────────────────┘ │
└───────────────────────────┘
```

### 8.2 Tarjeta de producto (RF-03, RF-04, UI §3)

```
┌─────────────────────────┐
│ [imagen 4:3, fondo papel]│  ♡  ← favorito, 44×44 px
│                         │
│ Nombre del producto en  │  t-h3, máx. 2 líneas
│ hasta dos líneas        │
│ Marca, modelo           │  t-meta (solo si existen)
│                         │
│ (◯╲) $1,249.00          │  t-precio; lente solo si corresponde
│ Precio más bajo en 4    │  t-meta; "en 1 tienda" en singular
│ tiendas                 │
└─────────────────────────┘
```
- Toda la tarjeta es el enlace al detalle; el corazón es un botón aparte (no anidado en el enlace).
- Sin imagen: marco `tierra` con la silueta monocroma de la lupa y texto alternativo "Imagen no disponible".
- Sin precio disponible: "Sin precio disponible por ahora", nunca `$0.00`.
- Variante horizontal (móvil): imagen 96 px a la izquierda, texto a la derecha.

### 8.3 Resultados y exploración por categoría (UI §3, FLUJO-1, FLUJO-2)

```
Escritorio
┌──────────────────────────────────────────────────────────────────────┐
│ [logo]  ┌ buscador compacto con la consulta ┐        Favoritos      │
├──────────────────────────────────────────────────────────────────────┤
│ 24 resultados para "laptop"                Ordenar por: [Precio ▾]   │
│ [Filtro: Categoría ▾]   ← solo filtros que funcionan (UI §3)         │
│ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐                                  │
│ │      │ │      │ │      │ │      │   4 columnas ≥ 1200 px           │
│ └──────┘ └──────┘ └──────┘ └──────┘   3 columnas tableta horizontal  │
│ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐   2 columnas tableta vertical    │
│ └──────┘ └──────┘ └──────┘ └──────┘   1 columna móvil (tarj. horiz.) │
│                 [Ver más resultados]                                 │
└──────────────────────────────────────────────────────────────────────┘
```
- El número de resultados es el título; no hay subtítulo decorativo.
- Exploración por categoría usa la misma plantilla con el nombre de la categoría como `t-h1`.

### 8.4 Detalle de producto (UI §4, RF-05…RF-11, RF-18)

```
Escritorio (≥ 1024 px): información a la izquierda, comparativa adyacente
┌──────────────────────────────────────────────────────────────────────┐
│ Inicio / Computadoras y accesorios                                   │
├───────────────────────────────────────┬──────────────────────────────┤
│ ┌───────────────────────────┐         │ Precios en tiendas           │
│ │                           │         │ 4 tiendas, ordenadas por     │
│ │     imagen principal      │         │ precio                       │
│ │                           │         │ ┌──────────────────────────┐ │
│ └───────────────────────────┘         │ │(◯╲) Mejor precio          │ │
│ [mini][mini][mini]  galería si existe │ │Tienda A        $1,249.00 │ │
│                                       │ │Disponible según la tienda│ │
│ Nombre del producto (t-h1, Literata)  │ │Consultado hoy, 14:20     │ │
│ Marca X, modelo Y          [♡ Guardar]│ │        [Ir a Tienda A]   │ │
│                                       │ ├──────────────────────────┤ │
│ Descripción (≤ 70 caracteres/línea)   │ │Tienda B        $1,289.00 │ │
│                                       │ │Disponibilidad no         │ │
│ Especificaciones                      │ │confirmada                │ │
│  Procesador ............ dato         │ │Consultado ayer, 09:10    │ │
│  Memoria ............... dato         │ │        [Ir a Tienda B]   │ │
│                                       │ └──────────────────────────┘ │
│                                       │ El envío y otros cargos no   │
│                                       │ están incluidos salvo que se │
│                                       │ indique. (RN-7)              │
├───────────────────────────────────────┴──────────────────────────────┤
│ Historial de precios                                                 │
│ [gráfico de escalones por tienda + tabla accesible equivalente]      │
└──────────────────────────────────────────────────────────────────────┘
```
- La columna de comparativa es **pegajosa** en escritorio mientras se recorre la información (*propuesta*).
- Botón por oferta: "Ir a Tienda A" (nombra el destino, abre pestaña nueva, con indicación "se abre en otra pestaña" para lectores de pantalla) (RF-09, RN-6, T-FE-069).
- Si la tienda tiene logo, aparece a 24 px junto al nombre; si no, solo el nombre (UI §4).
- Envío/impuestos: solo se muestra "Incluye envío" cuando la fuente lo da de forma clara y comparable (RN-7). Si no, la nota general de la columna.

```
Móvil (una columna; comparativa debajo de la información principal)
┌───────────────────────────┐
│ ‹ Volver                  │
│ [imagen, deslizable]      │
│ Nombre del producto       │
│ Marca X, modelo Y         │
│ (◯╲) $1,249.00 en Tienda A│  ← resumen; enlaza al bloque de ofertas
│ [♡ Guardar en favoritos]  │
│ ───────────────────────── │
│ Precios en tiendas        │
│ ┌───────────────────────┐ │
│ │ oferta apilada        │ │  ← cada oferta es un bloque, no una tabla
│ │ [  Ir a Tienda A  ]   │ │     botón a todo el ancho, 48 px de alto
│ └───────────────────────┘ │
│ Descripción               │
│ Especificaciones (plegable)│
│ Historial de precios      │
└───────────────────────────┘
```

### 8.5 Historial de precios (UI §6, RF-10, RF-11)

- Gráfico **de escalones** (el precio se mantiene hasta el siguiente registro): honesto con datos discretos.
- **Huecos sin datos = línea cortada**, nunca línea continua (UI §6: "no presentar periodos sin datos como precios constantes"). El criterio de hueco depende de D-01/D-09.
- Cada punto registrado lleva marcador; al tocar o enfocar un punto: "Tienda B, $1,289.00, consultado el 2 dic 2026".
- Etiqueta directa de tienda al final de cada serie; leyenda con forma + color (§3.4).
- Debajo, una tabla equivalente "Ver registros" (fecha, tienda, precio) para accesibilidad y para móvil.
- Con un único registro: se muestra el registro, sin línea, con texto "Aún hay un solo registro de precio para este producto".

### 8.6 Favoritos (RF-12, UI §5)

```
┌──────────────────────────────────────────────┐
│ Favoritos (3)                                │
│ Se guardan en este navegador.                │
│ ┌──────┐ ┌──────┐ ┌──────────────────────┐   │
│ │tarj. │ │tarj. │ │ Producto no disponible│  │
│ └──────┘ └──────┘ │ Ya no lo estamos      │  │
│                   │ siguiendo.            │  │
│                   │ [Quitar de favoritos] │  │
│                   └──────────────────────┘   │
└──────────────────────────────────────────────┘
```
- Producto inactivo: tarjeta atenuada (imagen en escala de grises, texto en `pelaje`) con acción para quitarlo; la vista no se rompe (UI §5).
- Acción con el mismo nombre en todo el flujo: botón "Guardar en favoritos" → aviso "Guardado en favoritos"; "Quitar de favoritos" → "Quitado de favoritos" con "Deshacer".

### 8.7 Administración (UI §7, RF-13…RF-16, USER_FLOWS §6–§7)

Misma paleta y Source Sans 3; sin mascota ni lente. Más densa, orientada a tareas.

```
┌───────────────┬──────────────────────────────────────────────────────┐
│ DealMatch     │ Coincidencias pendientes (12)                        │
│ Administración│                                                      │
│               │ ┌──────────────────────────────────────────────────┐ │
│ Resumen       │ │ Oferta de Tienda C          Producto propuesto   │ │
│ Tiendas       │ │ "Laptop X 14 16GB"          Laptop X 14" 8GB     │ │
│ Categorías    │ │ Memoria: 16 GB   ≠          Memoria: 8 GB        │ │
│ Productos     │ │ [Aprobar] [Rechazar] [Mantener separado]          │ │
│ Coincidencias │ └──────────────────────────────────────────────────┘ │
│ Recopilaciones│                                                      │
│ Errores       │                                                      │
│ ───────────── │                                                      │
│ admin@…       │                                                      │
│ [Cerrar sesión]│                                                     │
└───────────────┴──────────────────────────────────────────────────────┘
```
- Las diferencias de características entre oferta y producto se marcan con `≠` y texto en `error`, para que una variante incompatible no se apruebe por descuido (RN-4, RNF-07).
- "Desactivar" (no "Eliminar") en tiendas, categorías y productos; confirmación con diálogo que dice qué deja de mostrarse.
- Ejecuciones de extracción: tabla con tienda, inicio, fin, estado y ofertas procesadas; estado con texto, no solo color.
- Errores: módulo, operación, tienda y momento (RNF-06), sin trazas técnicas a la vista por defecto.
- Móvil: el menú lateral pasa a un menú desplegable; las tablas se transforman en bloques apilados (UI §9).
- Acceso: pantalla mínima con logotipo, "Entrar con Google" y, si el correo no está autorizado, "Esta cuenta no tiene acceso al panel. Pide a un administrador que la autorice." (D-06).

---

## 9. Estados de interfaz (UI §8) y voz

Cada vista que carga datos implementa los 5 estados. La mascota aparece en vacíos y errores de página completa, no en errores dentro de un componente.

| Estado | Tratamiento visual | Texto (ejemplo, español, sentence case) |
|---|---|---|
| Cargando | Esqueletos con la forma real del contenido, en `borde`; sin spinner a pantalla completa | (sin texto; `aria-busy` y "Cargando resultados" para lectores) |
| Datos disponibles | Contenido normal | — |
| Sin resultados | Mascota buscando con la lupa + texto + acción | "No encontramos productos para "laptop gamer 64gb". Prueba con menos palabras o explora una categoría." [Ver categorías] |
| Error recuperable | Bloque `error-claro` con texto `error` + reintento | "No pudimos cargar los precios. Revisa tu conexión e inténtalo de nuevo." [Reintentar] |
| No disponible o desactualizado | Etiqueta píldora `laton-claro` / `laton-oscuro` junto a la fecha | "Precio desactualizado: consultado el 2 dic 2026" (umbral en D-02) |

Disponibilidad (RN-8), siempre como dato de la tienda:

| Dato recibido | Texto |
|---|---|
| La tienda indica disponible | "Disponible según la tienda" |
| La tienda indica agotado | "Agotado según la tienda" |
| Desconocido | "Disponibilidad no confirmada" (nunca "Agotado") |

**Voz:** frases cortas, verbos simples, sin disculpas ni bromas en errores, sin detalles técnicos (UI §8). Los botones dicen lo que pasa: "Buscar", "Ir a Tienda A", "Guardar en favoritos", "Reintentar", "Aprobar coincidencia". Sin flechas al final de botones, sin cadenas de metadatos unidas con puntos medios, sin "tiempo real".

---

## 10. Responsive (UI §9, RNF-01)

| Rango (*propuesta*) | Comportamiento |
|---|---|
| < 600 px | Una columna, navegación compacta (logo, favoritos, menú), tarjetas horizontales, ofertas apiladas, botones a todo el ancho |
| 600–1023 px | Rejilla de 2–3 columnas; en el detalle, la comparativa va debajo de la información a ancho completo |
| ≥ 1024 px | Detalle en dos columnas (información 7/12, comparativa 5/12), rejilla de 4 columnas en resultados |

- Sin scroll horizontal de página en ningún ancho (los carruseles de chips y galería tienen su propio desplazamiento).
- Objetivos táctiles ≥ 44×44 px (*propuesta*, coherente con T-RSP-006).
- Viewports de verificación: 375×812, 768×1024, 1440×900 (*propuesta*, iguales a la suite TDD).

---

## 11. Accesibilidad y movimiento (piso de calidad)

1. Contraste AA de texto verificado en §3.3.
2. Foco de teclado visible: anillo de 2 px `laton` con 2 px de separación, en todos los controles.
3. Orden de tabulación = orden visual; en el detalle, "Precios en tiendas" es un punto de salto ("Ir a precios").
4. Gráfico de historial con tabla equivalente y descripción textual.
5. `lang="es"` en el documento.
6. Movimiento: solo el dibujo de la lente (§6), el despliegue de paneles y el aviso de favoritos. Sin entradas animadas de secciones ni transiciones en cada tarjeta. Todo se desactiva con `prefers-reduced-motion`.
7. Imágenes de producto con `alt` = nombre del producto.

---

## 12. Tokens de diseño (referencia para implementación)

Nombres canónicos que la implementación debe exponer como variables (el formato concreto lo decide el stack; esto no es código del proyecto):

```text
color.tinta          #2E221C     color.laton-oscuro   #7A5410
color.pelaje         #6F5444     color.laton-claro    #F7EBD3
color.tierra         #F1ECE4     color.musgo-claro    #E3EFE7
color.papel          #FFFFFF     color.error          #A8321F
color.musgo          #24694A     color.error-claro    #F8E4DF
color.laton          #B07D22     color.enlace         #1E5785
color.borde          #DCD3C7

font.titulo          Literata
font.interfaz        Source Sans 3
radius.control 8  radius.tarjeta 12  radius.ficha 4  radius.pildora 999
space 4 8 12 16 24 32 48 64
```

---

## 13. Revisión del plan contra el brief y los clichés (skill *frontend-design*)

Primera versión del plan y qué se cambió:

| Primera idea | Por qué se descartó | Cambio |
|---|---|---|
| Fondo crema `#F4F1EA` + serif de alto contraste + acento terracota | Es el cliché n.º 1 de diseño generado | Fondo `tierra` `#F1ECE4` más gris-tierra, serif de **libro** (Literata, bajo contraste) y acento verde `musgo`; el latón queda reservado a la lente |
| Hero con número grande ("+5,000 productos") y degradado | Cliché de hero; además no tenemos ese dato | Hero = el buscador con el topo saliendo de la tierra |
| Todas las superficies como tarjetas iguales con la misma sombra | Cliché "kit SaaS" | Radios por jerarquía, sin sombras; el panel de ofertas es una ficha, no una tarjeta |
| Etiquetas en mayúsculas sobre cada sección | Cliché de "eyebrow" | Títulos en sentence case, sin etiqueta superior |
| Fuente monoespaciada para precios y fechas | Cliché de dato pequeño | Cifras tabulares de Source Sans 3 |
| "Mejor precio" en un distintivo verde brillante | Genérico; además dependía solo del color | La lente (aro de latón + texto), única pieza audaz y ligada a la mascota |
| Línea continua en el historial | Contradice UI §6 | Escalones con huecos visibles |

Accesorio quitado al final (regla de Chanel): textura de papel en el fondo. El brief pide "textura mínima" y competía con la legibilidad de precios.

---

## 14. Trazabilidad con la suite TDD

| Sección de este documento | Pruebas que la verifican |
|---|---|
| §4.3 (formato de precio y fecha), §9 disponibilidad | T-FE-02x, T-FE-06x, T-FE-028 (bloqueada por D-13) |
| §6 la lente | T-CMP-0xx, T-FE-06x; casos bloqueados por D-02, D-03, D-04, D-10 |
| §8.4 enlace a tienda | T-FE-069 |
| §8.5 historial | Pruebas de historial en `05_TESTS_FRONTEND.md` y `02_TESTS_DOMINIO_BACKEND.md` (T-HIS), D-09 |
| §8.6 favoritos | T-FAV-xxx |
| §8.7 administración | `03_TESTS_API_ADMIN_AUTH.md` (T-AUT, D-06) |
| §9 estados | T-FE-08x |
| §10 responsive | T-RSP-xxx (T-RSP-006 área táctil) |
| §7 mascota y logotipo | `08_ACEPTACION_IDENTIDAD_VISUAL.md` (T-VIS) |

**Pruebas de diseño nuevas propuestas** (para añadir a `05_TESTS_FRONTEND.md` si se aprueba este documento):

| ID | Dado / Cuando / Entonces |
|---|---|
| T-DS-001 | **Dado** cualquier par texto/fondo de §3.3, **entonces** el contraste medido cumple ≥ 4.5:1 (≥ 3:1 para `laton` como no-texto). |
| T-DS-002 | **Dado** el detalle de un producto, **entonces** el color `laton` solo aparece en la lente, el foco y la mascota. |
| T-DS-003 | **Dado** cualquier vista, **entonces** ningún texto visible usa mayúsculas sostenidas por estilo. |
| T-DS-004 | **Dado** una lista de ofertas, **entonces** los precios usan cifras tabulares y quedan alineados a la derecha. |
| T-DS-005 | **Dado** `prefers-reduced-motion`, **entonces** la lente aparece ya dibujada y no hay animaciones. |
| T-DS-006 | **Dado** un historial con un periodo sin registros, **entonces** la serie se interrumpe en ese periodo. |
| T-DS-007 | **Dado** cualquier control con foco de teclado, **entonces** el anillo de foco es visible (2 px, `laton`). |
| T-DS-008 | **Dado** cualquier vista en 375 px de ancho, **entonces** no existe desplazamiento horizontal de página. |

---

## 15. Decisiones de diseño abiertas

| ID | Decisión | Afecta |
|---|---|---|
| D-13 | `$` vs `US$` | §4.3, todos los precios |
| D-02 | Umbral de "desactualizado" | §9, lente |
| D-03, D-04, D-10 | Empate, agotadas y oferta única en "Mejor precio" | §6 |
| DS-01 (nueva) | Aprobar el tema "Madriguera" frente a un tema del catálogo | §2–§3 |
| DS-02 (nueva) | Aprobar Literata + Source Sans 3 (licencias OFL, autoalojadas) | §4 |
| DS-03 (nueva) | Rosado de hocico `#D9A79A` para la ilustración de la mascota | §7 |

## Revisión v2 (fase 6, rediseño tras primera revisión visual)

Revisión hecha con la skill de diseño de Anthropic sobre la demo real de Panamá.

| Problema encontrado | Cambio |
|---|---|
| Literata y Source Sans 3 nunca se cargaban: todo salía en la serif del sistema (Times) | Fuentes variables empaquetadas con `@fontsource-variable`, sin CDN (T-DS-009) |
| Categorías como chips sueltos, sin jerarquía | Lista de enlaces "túneles" con separadores de tinta (T-DS-010) |
| Ofertas recientes como tarjetas genéricas repetidas | Libreta: filas con producto, tienda, precio tabular y fecha (T-DS-011) |
| La comparativa no decía cuánto se ahorra | Cada oferta no ganadora indica "$X por encima de la oferta más baja", solo si es comparable (T-DS-012). Se evita la frase "mejor precio" para que nada compita con la etiqueta única de la lente |
| El nombre del producto quedaba debajo de la imagen | El encabezado (nombre, marca/modelo, precio más bajo) abre la página (T-DS-013) |
| Las cifras del eje del historial se montaban sobre las líneas | Margen izquierdo reservado para el eje (T-DS-014) |
| En móvil el buscador del encabezado tocaba los bordes | Relleno lateral de 16 px en el encabezado |

Ritmo: escala 8 px; superficies Papel sobre Tierra con borde de 1 px Tinta al 12 %; sombras eliminadas salvo el foco.

## Revisión v3 — Sistema "Editorial Bento" (fase 7)
Fuente: `docs/design/SISTEMA_EDITORIAL_BENTO.md` (especificación entregada por el usuario el 2026-12-11), aplicada con la skill de diseño.
- Sustituye la paleta Madriguera por los tokens del sistema (fondo #F8F7F4, superficie #FFFFFF, texto #161917, primario #146C43). Contraste AA verificado.
- Tipografía: Newsreader (titulares) + Plus Jakarta Sans (interfaz y precios), alojadas en el proyecto.
- Inicio: titular editorial + buscador + sugerencias; mascota en círculo con animación suave (se desactiva con `prefers-reduced-motion`).
- Categorías en bento de 6 columnas: 2 bloques grandes y 3 normales, cada uno con productos y precios comparados (datos del backend: `product_count`, `offer_count`).
- Ofertas recientes con miniatura y pastilla "Mejor precio" SOLO cuando el backend la marca (`is_best_price`).
- Reglas intactas: la interfaz nunca decide el Mejor precio; fechas visibles; no se inventan puntos de historial.
- Pruebas: T-EB-101…104 (backend) y suite `frontend/tests/unit/fase7`.

## Revisión v4 (fase 8): bento 3×2 con escenario del topo
Fuente: `docs/design/BENTO_ESCENARIO_TOPO.md` (texto del cliente) y las 5 ilustraciones del topo en `frontend/public/topo/`.
- Cuadrícula 3×2 sin huecos: Electrónicos · **escenario** · Supermercado / Hogar · Maquillaje · Medicamentos. En móvil, una columna con el escenario arriba.
- Escenario central: en reposo, el topo con la lupa y el total real de precios. Al pasar el cursor o enfocar una categoría, aparece su ilustración y "Ahorra hasta N % comparando tiendas", calculado en el backend (T-EB-112). Si no hay ahorro calculable, no se muestra un porcentaje.
- Cada tarjeta: nombre, conteos, hasta 3 miniaturas reales del producto y "Desde $X" (precio de entrada real, T-EB-111). Sin imágenes, no se inventan miniaturas (Medicamentos y Supermercado vienen de datasets sin foto).
- Movimiento reducido: sin animación si el usuario lo pide.
