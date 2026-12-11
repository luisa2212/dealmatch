Rediseña la sección "Explora por categoría" de DealMatch usando una estructura **Editorial Bento de 6 bloques (3 columnas × 2 filas)** sin huecos ni tarjetas huérfanas, manteniendo el sistema de color actual (`#F8F7F4` fondo, `#FFFFFF` tarjetas, `#161917` texto, `#57534E` texto secundario, `#146C43` verde marca, `#E6E3DC` bordes).

### 1. Geometría del Bento Grid (3 × 2 en desktop, 2 columnas en tablet, 1 en móvil)
Distribuye los 6 bloques de altura equilibrada (`min-h-[210px]`, `rounded-2xl`):
- **Fila 1:**
  1. `Electrónicos` (Tarjeta de categoría con productos)
  2. **Escenario Central del Topo** (Bloque interactivo dinámico, ubicado en la posición central superior)
  3. `Supermercado` (Tarjeta de categoría con productos)
- **Fila 2:**
  4. `Hogar` (Tarjeta de categoría con productos)
  5. `Maquillaje` (Tarjeta de categoría con productos)
  6. `Medicamentos` (Tarjeta de categoría con productos)

*(En móvil, coloca el Escenario Central del Topo como un banner compacto arriba o intégralo sutilmente, seguido de las 5 categorías en lista/grid).*

### 2. Bloque Central: Escenario Interactivo del Topo
Este bloque funciona como el corazón visual del Bento y reacciona al `hover` / `focus` de cualquiera de las 5 tarjetas de categoría:
- **Estilo visual:** Fondo suave diferenciado (`#F1EFEA` o degradado sutil hacia `#ECFDF5` al activarse), borde `1px solid #E6E3DC`, sin parecer una tarjeta de categoría más.
- **Estado por defecto (sin hover):** Muestra al topo principal con su lupa (animación *idle* muy sutil de flotación/respiración) y un texto editorial corto debajo: *"Explora precios reales en Panamá"* + dato global (ej. *"355 precios comparados hoy"*).
- **Estado interactivo (al hacer hover en una categoría):**
  - Hace una transición suave con física de resorte (*spring crossfade + ligero scale*) hacia la ilustración del topo correspondiente a esa categoría:
    - *Electrónicos:* Topo con audífonos y tablet + 2 ondas sonoras sutiles animadas en CSS/SVG.
    - *Supermercado:* Topo empujando carrito con ligero deslizamiento horizontal elástico.
    - *Hogar:* Topo en cama con un halo cálido suave detrás.
    - *Maquillaje:* Topo con brocha y labial + 2 destellos dorados (`✦`) discretos.
    - *Medicamentos:* Topo con botiquín + pulso verde suave (*ripple*) detrás.
  - Actualiza el texto inferior dinámicamente con un micro-resumen de esa categoría (ej. *"Electrónicos · Ahorra hasta 22% comparando tiendas"*).
- **Accesibilidad:** Respeta `prefers-reduced-motion: reduce` mostrando solo el cambio de imagen sin transiciones de movimiento.

### 3. Las 5 Tarjetas Bento de Categorías (Productos reales, sin íconos genéricos)
Elimina por completo los íconos lineales pequeños y el espacio vacío. Cada tarjeta de categoría debe incluir:
- **Encabezado:** Nombre de la categoría en fuente Serif (`#161917`), subtítulo compacto (`25 productos · 55 precios`) y una flecha discreta (`→`) que se desplaza a la derecha en hover.
- **Muestra visual de productos (parte inferior de la tarjeta):**
  - Muestra **2 o 3 miniaturas reales de productos** de esa categoría en pequeños marcos limpios (`bg-[#F8F7F4] rounded-xl p-2 border border-[#E6E3DC]`) con ligero efecto de elevación en hover.
  - Incluye una pastilla (*pill*) verde (`bg-[#DCFCE7] text-[#146C43]`) con el precio de entrada o mejor oferta actual de esa categoría (ej. `Desde $2.89` o `Mejor oferta: $14.00`).
- **Interacción:** Al pasar el cursor sobre una tarjeta, su borde cambia suavemente a `#146C43`, se eleva ligeramente (`-translate-y-0.5`), y dispara el cambio de estado en el **Bloque Central del Topo**.