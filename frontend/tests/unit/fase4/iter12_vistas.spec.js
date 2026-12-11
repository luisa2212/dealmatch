// Iteración 12 — vistas: Inicio, Resultados, Categoría, Detalle y estados (UI §2–§8; FLUJO-1, FLUJO-2).
import { describe, it, expect, beforeEach, vi } from 'vitest'
import { mockApi, ok, montarEn, flushPromises } from './helpers'
import { categorias, tarjeta, pagina, detalle, historial, recientes, oferta } from './fixtures'

beforeEach(() => { localStorage.clear(); document.body.innerHTML = '' })

const base = (extra = {}) => ({
  '/api/categories/': ok(categorias),
  '/api/offers/recent/': ok(recientes),
  ...extra,
})

describe('Inicio (UI §2)', () => {
  it('T-FE-001 logotipo con texto alternativo "DealMatch"', async () => {
    mockApi(base()); const { w } = await montarEn('/')
    expect(w.find('[aria-label="DealMatch"], img[alt="DealMatch"]').exists()).toBe(true)
  })
  it('T-FE-002 buscador con etiqueta accesible en español', async () => {
    mockApi(base()); const { w } = await montarEn('/')
    const input = w.find('input[type="search"]')
    expect(input.exists()).toBe(true)
    expect(input.attributes('aria-label')).toMatch(/Busca/)
  })
  it('T-FE-003 categorías cargadas desde la API (no fijas en código)', async () => {
    const llamadas = mockApi(base()); const { w } = await montarEn('/')
    expect(llamadas).toContain('/api/categories/')
    expect(w.text()).toContain('Electrónicos'); expect(w.text()).toContain('Medicamentos')
    expect(w.find('a[href="/categoria/9"]').exists()).toBe(true)
  })
  it('T-FE-004 acceso visible a Favoritos', async () => {
    mockApi(base()); const { w } = await montarEn('/')
    expect(w.find('a[href="/favoritos"]').exists()).toBe(true)
  })
  it('T-FE-005 ofertas recientes con fecha', async () => {
    mockApi(base()); const { w } = await montarEn('/')
    expect(w.text()).toContain('Ofertas recientes')
    expect(w.text()).toContain('Iluminador Skin Glow')
    expect(w.text()).toMatch(/Consultado/)
  })
  it('T-FE-006 sin ofertas con fecha confiable: no hay sección "recientes"', async () => {
    mockApi(base({ '/api/offers/recent/': ok({ results: [{ ...recientes.results[0], checked_at: null }] }) }))
    const { w } = await montarEn('/')
    expect(w.text()).not.toContain('Ofertas recientes')
  })
  it('T-FE-040 buscar navega a resultados con la consulta en la URL', async () => {
    mockApi(base({ '/api/products/': ok(pagina([tarjeta()])) }))
    const { w, router } = await montarEn('/')
    await w.find('input[type="search"]').setValue('jbl')
    await w.find('form[role="search"]').trigger('submit')
    await vi.waitFor(() => expect(router.currentRoute.value.path).toBe('/buscar'))
    expect(router.currentRoute.value.query.q).toBe('jbl')
  })
})

describe('Resultados y categoría (UI §3)', () => {
  it('T-FE-041 resultados como tarjetas, con el conteo como título', async () => {
    mockApi(base({ '/api/products/': (u) => ok(pagina(u.searchParams.get('q') === 'jbl' ? [tarjeta(), tarjeta({ id: 64, name: 'Otro' })] : [])) }))
    const { w } = await montarEn('/buscar?q=jbl')
    expect(w.findAll('[data-testid="tarjeta"]').length).toBe(2)
    expect(w.find('h1').text()).toContain('2 resultados para "jbl"')
  })
  it('T-FE-042 solo ordenamientos que la API soporta, y cambiarlo llega a la API', async () => {
    const llamadas = mockApi(base({ '/api/products/': ok(pagina([tarjeta()])) }))
    const { w, router } = await montarEn('/buscar?q=jbl')
    const opciones = w.findAll('select[data-testid="orden"] option').map((o) => o.element.value)
    expect(opciones.every((v) => ['', 'price', '-price', 'name', '-name'].includes(v))).toBe(true)
    await w.find('select[data-testid="orden"]').setValue('price'); await flushPromises()
    expect(router.currentRoute.value.query.orden).toBe('price')
    expect(llamadas.some((l) => l.includes('ordering=price'))).toBe(true)
  })
  it('T-FE-043 categoría muestra su nombre y sus productos', async () => {
    mockApi(base({ '/api/categories/9/products/': ok(pagina([tarjeta()])) }))
    const { w } = await montarEn('/categoria/9')
    expect(w.find('h1').text()).toContain('Electrónicos')
    expect(w.findAll('[data-testid="tarjeta"]').length).toBe(1)
  })
  it('T-FE-044 paginación sin perder la consulta', async () => {
    const llamadas = mockApi(base({ '/api/products/': (u) => ok(pagina([tarjeta({ id: Number(u.searchParams.get('page') || 1) })], { count: 40, num_pages: 2, page: Number(u.searchParams.get('page') || 1) })) }))
    const { w, router } = await montarEn('/buscar?q=jbl')
    await w.find('[data-testid="pagina-siguiente"]').trigger('click'); await flushPromises()
    expect(router.currentRoute.value.query).toMatchObject({ q: 'jbl', pagina: '2' })
    expect(llamadas.some((l) => l.includes('q=jbl') && l.includes('page=2'))).toBe(true)
  })
})

describe('Estados de interfaz (UI §8; T-FE-080…085)', () => {
  it('T-FE-080 estado cargando mientras la solicitud está en curso', async () => {
    let soltar; globalThis.fetch = () => new Promise((r) => { soltar = r })
    const { w } = await montarEn('/buscar?q=jbl')
    expect(w.find('[aria-busy="true"]').exists()).toBe(true)
    soltar({ ok: true, status: 200, json: async () => pagina([]) })
  })
  it('T-FE-082 sin resultados: mensaje comprensible con sugerencia de explorar categorías', async () => {
    mockApi(base({ '/api/products/': ok(pagina([])) }))
    const { w } = await montarEn('/buscar?q=zzzz')
    expect(w.text()).toContain('No encontramos productos para "zzzz"')
    expect(w.find('a[href="/#categorias"], a[href="/"]').exists()).toBe(true)
  })
  it('T-FE-083 error de red con "Reintentar" que repite la solicitud', async () => {
    let n = 0
    const llamadas = mockApi(base({ '/api/products/': () => (++n === 1 ? new TypeError('Failed to fetch') : ok(pagina([tarjeta()]))) }))
    const { w } = await montarEn('/buscar?q=jbl')
    const b = w.findAll('button').find((x) => x.text() === 'Reintentar')
    expect(b).toBeTruthy()
    await b.trigger('click'); await flushPromises()
    expect(llamadas.filter((l) => l.startsWith('/api/products/')).length).toBe(2)
    expect(w.findAll('[data-testid="tarjeta"]').length).toBe(1)
  })
  it('T-FE-085 los errores no muestran códigos, JSON ni rutas internas', async () => {
    mockApi(base({ '/api/products/': { status: 500, body: { detail: 'Traceback (most recent call last)' } } }))
    const { w } = await montarEn('/buscar?q=jbl')
    expect(w.text()).not.toMatch(/500|traceback|\/api|\{/i)
  })
})

describe('Detalle de producto (UI §4; T-FE-060…074)', () => {
  const api = (d = detalle(), h = historial) => base({ '/api/products/63/': ok(d), '/api/products/63/history/': ok(h) })

  it('T-FE-060 imagen, nombre, descripción y especificaciones', async () => {
    mockApi(api()); const { w } = await montarEn('/producto/63')
    expect(w.find('h1').text()).toBe('Bocina JBL Party Box 130')
    expect(w.find('img[alt="Bocina JBL Party Box 130"]').exists()).toBe(true)
    expect(w.text()).toContain('Bocina portátil de 200 W.')
    expect(w.text()).toContain('Potencia'); expect(w.text()).toContain('200 W')
  })
  it('T-FE-061 sin galería con una sola imagen; con galería si hay varias', async () => {
    mockApi(api()); let { w } = await montarEn('/producto/63')
    expect(w.find('[data-testid="galeria"]').exists()).toBe(false)
    document.body.innerHTML = ''
    mockApi(api(detalle({ images: ['https://a/1.jpg', 'https://a/2.jpg'] }))); ({ w } = await montarEn('/producto/63'))
    expect(w.findAll('[data-testid="galeria"] button').length).toBe(2)
  })
  it('T-FE-062 sin especificaciones: "No hay especificaciones disponibles"; sin descripción no hay texto vacío', async () => {
    mockApi(api(detalle({ specifications: [], specifications_available: false, description: null, description_available: false })))
    const { w } = await montarEn('/producto/63')
    expect(w.text()).toContain('No hay especificaciones disponibles')
    expect(w.text()).not.toMatch(/null|undefined/)
  })
  it('T-FE-063 cada oferta: tienda, precio, disponibilidad, fecha y botón a la tienda', async () => {
    mockApi(api()); const { w } = await montarEn('/producto/63')
    const filas = w.findAll('[data-testid="oferta"]')
    expect(filas.length).toBe(2)
    expect(filas[0].text()).toContain('Multimax'); expect(filas[0].text()).toContain('$319.97')
    expect(filas[0].text()).toContain('Disponible según la tienda'); expect(filas[0].text()).toMatch(/Consultado/)
    expect(filas[0].find('a').text()).toContain('Ir a Multimax')
  })
  it('T-FE-064 exactamente una oferta con la etiqueta "Mejor precio" (la que marca el backend)', async () => {
    mockApi(api()); const { w } = await montarEn('/producto/63')
    const marcadas = w.findAll('[data-testid="oferta"]').filter((f) => f.text().includes('Mejor precio'))
    expect(marcadas.length).toBe(1)
    expect(marcadas[0].text()).toContain('Multimax')
  })
  it('T-FE-064 la interfaz no calcula el Mejor precio: si el backend no marca ninguna, no hay etiqueta', async () => {
    const d = detalle(); d.comparison.best_offer_id = null; d.comparison.offers.forEach((o) => { o.is_best_price = false })
    mockApi(api(d)); const { w } = await montarEn('/producto/63')
    expect(w.findAll('[data-testid="oferta"]').some((f) => f.text().includes('Mejor precio'))).toBe(false)
  })
  it('T-FE-065 las demás ofertas siguen visibles', async () => {
    mockApi(api()); const { w } = await montarEn('/producto/63')
    expect(w.text()).toContain('Titan'); expect(w.text()).toContain('$319.99')
  })
  it('T-FE-066 ninguna fecha dice "tiempo real" ni "actualizado ahora"', async () => {
    mockApi(api()); const { w } = await montarEn('/producto/63')
    expect(w.text()).not.toMatch(/tiempo real|actualizado ahora|en vivo/i)
  })
  it('T-FE-067 no_confirmado se muestra como "Disponibilidad no confirmada", nunca "Agotado"', async () => {
    mockApi(api()); const { w } = await montarEn('/producto/63')
    const titan = w.findAll('[data-testid="oferta"]')[1]
    expect(titan.text()).toContain('Disponibilidad no confirmada'); expect(titan.text()).not.toMatch(/Agotado/)
  })
  it('T-FE-068 aviso de que el precio publicado puede no incluir envío o impuestos', async () => {
    mockApi(api()); const { w } = await montarEn('/producto/63')
    expect(w.text()).toMatch(/puede no incluir envío/i)
  })
  it('T-FE-069 "Ir a tienda" abre la URL externa en pestaña nueva con noopener/noreferrer', async () => {
    mockApi(api()); const { w } = await montarEn('/producto/63')
    const a = w.findAll('[data-testid="oferta"]')[0].find('a')
    expect(a.attributes('href')).toBe('https://www.multimax.net/products/jbl')
    expect(a.attributes('target')).toBe('_blank')
    expect(a.attributes('rel')).toContain('noopener'); expect(a.attributes('rel')).toContain('noreferrer')
    expect(a.text()).toMatch(/se abre en otra pestaña/)
  })
  it('D-16 ofertas de dataset: el botón dice que lleva a la fuente oficial, no a la tienda', async () => {
    const d = detalle(); d.comparison.offers[1] = oferta({ id: 1, is_best_price: false, source: 'dataset', store: { id: 1, name: 'Farmacia X', logo_url: null }, url: 'https://www.datosabiertos.gob.pa/dataset/x' })
    mockApi(api(d)); const { w } = await montarEn('/producto/63')
    expect(w.findAll('[data-testid="oferta"]')[1].find('a').text()).toContain('Ver fuente de datos')
  })
  it('T-FE-070/071/073 historial titulado, por tienda y como tabla accesible', async () => {
    mockApi(api()); const { w } = await montarEn('/producto/63')
    expect(w.find('h2#historial').text()).toBe('Historial de precios')
    const filas = w.findAll('table[data-testid="tabla-historial"] tbody tr')
    expect(filas.length).toBe(2)
    expect(filas.map((f) => f.text()).join(' ')).toContain('Titan')
    expect(w.find('svg[data-testid="grafico-historial"]').exists()).toBe(true)
    expect(w.text()).toContain('Multimax'); // leyenda
  })
  it('T-FE-072 una sola consulta por tienda: puntos discretos, sin línea que sugiera precio constante', async () => {
    mockApi(api()); const { w } = await montarEn('/producto/63')
    expect(w.findAll('svg[data-testid="grafico-historial"] path[data-serie]').length).toBe(0)
    expect(w.findAll('svg[data-testid="grafico-historial"] [data-punto]').length).toBe(2)
  })
  it('T-FE-072 los huecos sin datos no se unen con una línea continua', async () => {
    const r = (m, p) => ({ offer_id: 1, store: { id: 7, name: 'Rey', logo_url: null }, price: p, currency: 'USD', checked_at: `2022-0${m}-15T17:00:00Z` })
    mockApi(api(detalle(), { product_id: 63, results: [r(1, '2.00'), r(2, '2.10'), r(5, '2.30'), r(6, '2.40')] }))
    const { w } = await montarEn('/producto/63')
    // ene→feb y may→jun son tramos; mar–abr es un hueco: 2 segmentos, no 1.
    expect(w.findAll('svg[data-testid="grafico-historial"] path[data-serie]').length).toBe(2)
  })
  it('T-FE-074 el detalle tiene acción de favorito', async () => {
    mockApi(api()); const { w } = await montarEn('/producto/63')
    expect(w.find('button[data-testid="favorito"]').exists()).toBe(true)
  })
  it('API 410: producto inactivo con mensaje propio, sin romper', async () => {
    mockApi(base({ '/api/products/63/': { status: 410, body: { status: 'inactivo' } }, '/api/products/63/history/': ok(historial) }))
    const { w } = await montarEn('/producto/63')
    expect(w.text()).toContain('Este producto ya no está disponible')
  })
})
