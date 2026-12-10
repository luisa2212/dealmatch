# API pública de DealMatch (solo lectura)

> Contrato verificado por `backend/tests/api/test_iter8_api_publica.py` (T-API-001…017, docs/tdd/03 §1).
> Las **rutas son propuesta** (03: "el contrato es lo que se prueba"). No hay cuentas de compradores
> ni favoritos de servidor (T-API-014): los favoritos viven en el navegador.

| Método | Ruta | Devuelve |
|---|---|---|
| GET | `/api/health/` | `{"status":"ok"}` |
| GET | `/api/categories/` | Categorías **activas**: `id`, `name`, `slug` |
| GET | `/api/categories/<id>/products/` | Tarjetas de la categoría (paginado). Inexistente o inactiva → **404** |
| GET | `/api/products/?q=texto` | Búsqueda: tarjetas paginadas. Sin resultados → **200** con lista vacía. Sin texto → **400** |
| GET | `/api/products/<id>/` | Detalle + `comparison` (ofertas, `is_best_price`, base de comparación) |
| GET | `/api/products/<id>/history/` | Registros de precio ordenados por fecha, con tienda de origen |
| GET | `/api/offers/recent/` | Ofertas recientes para inicio (máx. 12), la más reciente primero |

**Parámetros de listado:** `page`, `page_size` (máx. 50), `ordering` (`name`, `-name`, `price`, `-price`), `category` (solo búsqueda). Valores inválidos → 400.

**Tarjeta:** `id, name, image, brand, model, category, min_price, currency, price_checked_at, has_best_price, store_count`.
`min_price` es **el mismo precio** que la oferta marcada `is_best_price` en el detalle (T-API-017), incluso cuando se compara precio + envío.

**Producto desactivado:** **410** con `{"detail": "...", "status": "inactivo"}` (T-API-010, código fijado en esta iteración). Inexistente: **404**.

**Errores:** siempre JSON `{"detail": "<mensaje en español>"}`, sin trazas, SQL ni rutas internas, también con `DEBUG` activo. Escritura anónima (POST/PUT/PATCH/DELETE) → **405**.

**Honestidad del precio:** todo precio va con `checked_at`; ningún texto dice "tiempo real" (T-API-008, RN-5).

## Comportamientos que dependen de decisiones pendientes (docs/tdd/09)
- Empate de precios (D-03): ninguna oferta se marca; la tarjeta muestra el precio más bajo con `has_best_price=false`.
- Agotadas (D-04) y precios desactualizados (D-02): aún sin regla.
- Otras monedas (D-05): se listan con `comparable=false` y no compiten.
