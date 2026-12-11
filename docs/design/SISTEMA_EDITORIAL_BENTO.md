# Sistema de diseño de DealMatch

## 1. Dirección visual (Editorial Bento)

DealMatch combina:
- La claridad, confianza y jerarquía de un comparador de precios editorial.
- La estructura moderna y escaneable de un diseño modular **Bento Box**.
- Una apariencia cálida, profesional y accesible tanto para jóvenes como para adultos mayores.

**Principio de superficies:** Se evita el aspecto plano o "wireframe" y los fondos beige apagados. El fondo general utiliza un tono marfil muy claro (`#F8F7F4`) para que las tarjetas en blanco puro (`#FFFFFF`) destaquen con nitidez mediante bordes definidos y elevación sutil en interacción.

## 2. Sistema de color y contraste

Todos los textos y controles deben cumplir con el estándar de accesibilidad **WCAG AA** (contraste mínimo de 4.5:1 para texto normal y 3:1 para texto grande).

| Token | Color | Uso |
|---|---|---|
| `color-background` | `#F8F7F4` | Fondo general de la página (marfil cálido muy claro) |
| `color-surface` | `#FFFFFF` | Tarjetas de producto, bloques Bento y barra de búsqueda |
| `color-surface-soft` | `#F1EFEA` | Fondos secundarios, chips inactivos y áreas de apoyo |
| `color-primary` | `#146C43` | Botones principales (CTA), enlaces activos y acentos de marca |
| `color-primary-hover` | `#0F5132` | Estado hover/activo de botones principales |
| `color-text` | `#161917` | Texto principal, títulos y precios destacados (negro carbón) |
| `color-muted` | `#57534E` | Texto secundario, marcas, tiendas y fechas de consulta |
| `color-border` | `#E6E3DC` | Bordes de tarjetas Bento, inputs y divisores |
| `color-success-bg` | `#DCFCE7` | Fondo de etiquetas de ahorro ("Mejor precio", "Más barato") |
| `color-success-text` | `#146C43` | Texto dentro de etiquetas de ahorro y estados positivos |
| `color-warning` | `#B45309` | Advertencias y alertas de precio |
| `color-error` | `#B91C1C` | Errores y precios no disponibles |

**Regla de color:** El precio más bajo nunca debe comunicarse solo mediante color; siempre irá acompañado de una etiqueta explícita (ej. `"Mejor precio"` o `"Más barato en [Tienda]"`).

## 3. Tipografía

Se utiliza un emparejamiento editorial que aporta personalidad sin sacrificar la lectura rápida:
- **Títulos y encabezados (`font-display`):** Fuente Serif con carácter y alta legibilidad (ej. `Fraunces`, `Newsreader` o `Playfair Display`). Uso exclusivo para el logotipo, títulos de sección y encabezados de tarjetas Bento principales.
- **Interfaz, precios y datos (`font-sans`):** Fuente Sans-Serif geométrica y limpia (ej. `Inter` o `Plus Jakarta Sans`).
- **Números tabulares:** Aplicar siempre `font-variant-numeric: tabular-nums` en precios y fechas para facilitar la comparación visual en listas y tablas.
- **Legibilidad:** Priorizar tamaños cómodos en móvil y para personas con visión reducida (mínimo `14px` para metadatos/fechas y `16px` para cuerpo de texto). Nunca reducir en exceso el tamaño del precio ni de la fecha de consulta.

## 4. Componentes y patrones de interfaz

- **Barra superior (Navbar):** Fondo translúcido con desenfoque (`backdrop-blur-md`), borde inferior `color-border`, logotipo a la izquierda y navegación limpia a la derecha (incluyendo contador de favoritos en `color-primary`).
- **Buscador protagonista (Hero):** Barra amplia (`height: 56px`), fondo blanco, borde definido, botón de búsqueda integrado en `color-primary` y 3–4 chips de *búsquedas rápidas* debajo.
- **Categorías (Bento Grid):** Cuadrícula asimétrica con bordes redondeados (`16px`–`20px`) que da mayor espacio a las categorías más buscadas (ej. *Supermercado*, *Electrónicos*). Cada bloque incluye título en Serif, ícono limpio o foto recortada y un dato útil (ej. *"420 precios hoy"*).
- **Ofertas recientes:** Reemplazar listas con líneas punteadas por tarjetas horizontales compactas en 2 columnas. Cada elemento incluye miniatura cuadrada, nombre, tienda, fecha en `color-muted`, precio en negrita y pastilla de ahorro (`color-success-bg`).
- **Tarjetas de producto:** Superficie `color-surface`, `border-radius: 16px`, borde `color-border` y transición suave con borde `color-primary` en hover. Jerarquía estricta: imagen limpia con botón de favoritos → marca/modelo → título (máx. 2 líneas) → precio protagonista → etiqueta *pill* de tiendas comparadas → fecha de consulta.
- **Otros componentes:** Tabla/lista de ofertas por tienda, filtros y ordenamiento, gráfico de historial de precios, estados de carga (*skeleton loaders*), vacío y error, y navegación móvil accesible.

## 5. Mascota, logotipo y animación

La mascota es un topo de cuerpo redondeado, expresión amable, lentes grandes y lupa. Debe conservar la identidad de topo y no parecer un ratón, oso o hámster.

**Dirección de ilustración:**
- Ilustración original de cuento infantil clásico con contorno manual limpio y sencillo.
- Formas redondeadas, pocos detalles internos y colores cálidos con sombreado limitado.
- Evitar texturas fotográficas, render 3D, acuarela muy detallada o apariencia hiperrealista.
- No copiar el estilo, personajes, vestuario o diseños de Tintín, Paddington, Moomin o Sanrio (usar solo como referencia general de sencillez y calidez).

**Logotipo:** Combina la mascota y el texto *DealMatch* en Serif. Debe existir en versión horizontal, versión compacta y versión solo mascota para favicon/avatar.

**Animaciones y microinteracciones (Rive / Lottie / SVG):**
Las animaciones deben ser ligeras, sutiles y funcionales (nunca intrusivas):
- **Estado inactivo (*Idle*):** Parpadeo suave y movimiento ligero de la lupa en el Hero.
- **Interacción con el buscador (*Focus*):** Al hacer clic en la barra de búsqueda, el topo dirige la mirada y la lupa hacia el campo de texto.
- **Cargando (*Loading*):** Animación breve del topo buscando o escaneando mientras se consultan precios.
- **Estado vacío (*Empty State*):** El topo aparece confundido con un signo de interrogación cuando no hay resultados.

## 6. Accesibilidad

- Contraste mínimo WCAG AA entre texto y fondo en todos los estados.
- Controles con etiquetas claras y áreas táctiles cómodas (mínimo `44x44px` en móvil).
- No comunicar estados ni ahorros solo mediante color.
- Mantener foco visible (`focus-visible`) y navegación completa por teclado.
- Imágenes de producto con texto alternativo (`alt`) descriptivo.
- **Movimiento reducido:** Respetar estrictamente la preferencia del sistema `prefers-reduced-motion: reduce`, desactivando las animaciones de la mascota y transiciones decorativas cuando el usuario lo tenga activado.