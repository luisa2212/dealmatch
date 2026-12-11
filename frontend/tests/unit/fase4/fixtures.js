// Datos de prueba con la forma real de la API pública (docs/api/API_PUBLICA.md).
export const categorias = { results: [
  { id: 9, name: 'Electrónicos', slug: 'electronicos', product_count: 31, offer_count: 64 },
  { id: 6, name: 'Medicamentos', slug: 'medicamentos', product_count: 25, offer_count: 120 },
] }

export const tarjeta = (extra = {}) => ({
  id: 63, name: 'Bocina JBL Party Box 130', brand: 'JBL', model: 'JBLPB130BLKAM',
  category: { id: 9, name: 'Electrónicos' }, image: 'https://cdn.example/jbl.jpg',
  min_price: '319.97', currency: 'USD', price_checked_at: '2026-12-11T10:34:08+00:00',
  has_best_price: true, store_count: 2, ...extra,
})

export const pagina = (results, extra = {}) => ({
  count: results.length, page: 1, page_size: 20, num_pages: 1,
  state: results.length ? 'ok' : 'sin_resultados', results, ...extra,
})

export const oferta = (extra = {}) => ({
  id: 457, store: { id: 15, name: 'Multimax', logo_url: null }, title: 'Bocina JBL',
  url: 'https://www.multimax.net/products/jbl', price: '319.97', currency: 'USD',
  price_kind: 'precio_publicado', shipping_cost: null, charges_may_not_be_included: true,
  availability: 'disponible', availability_source: 'tienda', source: 'scraping',
  checked_at: '2026-12-11T10:34:08+00:00', is_current: true, comparable: true,
  comparable_total: '319.97', is_best_price: true, ...extra,
})

export const detalle = (extra = {}) => ({
  id: 63, name: 'Bocina JBL Party Box 130', brand: 'JBL', model: 'JBLPB130BLKAM',
  category: { id: 9, name: 'Electrónicos' }, description: 'Bocina portátil de 200 W.',
  description_available: true, images: ['https://cdn.example/jbl.jpg'], images_available: true,
  specifications: [{ key: 'Potencia', value: '200 W' }], specifications_available: true,
  variant_attributes: {}, status: 'activo',
  comparison: {
    product_id: 63, currency: 'USD', basis: 'precio_publicado', charges_may_not_be_included: true,
    single_offer: false, best_offer_id: 457,
    offers: [
      oferta(),
      oferta({ id: 363, store: { id: 16, name: 'Titan', logo_url: null }, url: 'https://www.titan.com.pa/products/jbl',
        price: '319.99', comparable_total: '319.99', is_best_price: false, availability: 'no_confirmado',
        availability_source: null, checked_at: '2026-12-11T03:41:11+00:00' }),
    ],
  },
  ...extra,
})

export const historial = { product_id: 63, results: [
  { offer_id: 363, store: { id: 16, name: 'Titan', logo_url: null }, price: '319.99', currency: 'USD', checked_at: '2026-12-11T03:41:11+00:00' },
  { offer_id: 457, store: { id: 15, name: 'Multimax', logo_url: null }, price: '319.97', currency: 'USD', checked_at: '2026-12-11T10:34:08+00:00' },
] }

export const recientes = { results: [
  { ...oferta({ id: 533, store: { id: 18, name: 'Aliss', logo_url: null }, price: '9.75' }), product: { id: 138, name: 'Iluminador Skin Glow', image: 'https://cdn.example/glow.jpg' } },
  { ...oferta({ id: 534, store: { id: 15, name: 'Multimax', logo_url: null }, price: '319.97', is_best_price: false }), product: { id: 63, name: 'Bocina JBL Party Box 130', image: null } },
] }
