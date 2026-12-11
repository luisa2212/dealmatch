# Fuentes de la captura única (demo DealMatch · Panamá)

Decisión D-01: **una sola captura**, sin actualización periódica. Los datos resultantes viven en
`snapshot.json` y se cargan en cualquier entorno sin red. El plan de captura revisado está en
`plan_panama.json` (qué producto es cada página o fila del dataset).

| Categoría | Fuente | Tipo | Licencia / condiciones | Fecha de los precios |
|---|---|---|---|---|
| Medicamentos | ACODECO — *Precios de Medicamentos CABAMED, septiembre 2019* (datosabiertos.gob.pa) | Dataset CSV (`datasets/acodeco_cabamed_2019-09.csv`) | CC0 | 18-sep-2019 |
| Supermercado | ACODECO — *Precios de productos de la Canasta Básica 2022*, enero a junio (datosabiertos.gob.pa) | Dataset CSV, un archivo por mes (`datasets/acodeco_cba_2022-MM.csv`) | CC-BY: **atribución a ACODECO** | Mensual, ene–jun 2022 (se registra el día 15 de cada mes) |
| Electrónicos y Hogar | Multimax (multimax.net) y Titan (titan.com.pa) | Scraping de la ficha pública de producto (`/products/<handle>.js`, Shopify) | `robots.txt` permite las páginas públicas de producto | Fecha de la captura |
| Maquillaje | Arrocha (arrocha.com) y Aliss (aliss.com.pa) | Arrocha: ficha pública Shopify · Aliss: página de producto (microdatos), URLs tomadas de su *sitemap* | `robots.txt` lo permite; Aliss bloquea búsquedas con parámetros, por eso se usan URLs del *sitemap*. Arrocha pide no automatizar compras: solo se leen precios | Fecha de la captura |

## Cómo se capturó (RNF-10)

- Agente de usuario identificable: `DealMatchBot/0.1 (+demo academica; github.com/luisa2212/dealmatch)`.
- Se lee y respeta `robots.txt` de cada tienda antes de pedir páginas; una ruta prohibida no se solicita.
- Pausa de 2 s entre solicitudes (3 s en Aliss) y tope de 150 solicitudes por tienda.
- Ante 429 o 503 se detiene la tienda, sin reintentos.
- Sin carrito, sin sesión, sin compras.

## Tiendas descartadas

- **Riba Smith (web)**: su `robots.txt` bloquea expresamente rastreadores de IA.
- **Super 99 (web)**: bloquea la sección de catálogo.
- **Farmacias Metro, Revilla, El Machetazo (web)**: no responden o devuelven error.
  (Riba Smith, Super 99 y El Machetazo sí aparecen, pero como datos del dataset oficial de ACODECO.)

## Limitaciones conocidas

- Los precios de ACODECO son de locales físicos: **no hay enlace a la tienda**; el enlace de la oferta apunta a la ficha del dataset (D-16).
- Los datasets son antiguos (2019 y 2022). La fecha se muestra siempre; nunca se presentan como precios actuales (D-17).
- CABAMED no incluye la provincia de Panamá.
- La coincidencia entre tiendas se revisó por código de modelo (Electrónicos y Hogar) y por nombre exacto de producto y tono (Maquillaje).

## Regenerar

```bash
npm run datos:capturar      # usa la red: vuelve a capturar y regenera snapshot.json
```
