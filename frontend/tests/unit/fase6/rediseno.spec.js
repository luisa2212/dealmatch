// Fase 6 — rediseño visual (skill frontend-design; DESIGN.md §16). Reglas verificables sin navegador.
import { describe, it, expect } from 'vitest'
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { mockApi, ok, montarEn } from '../fase4/helpers'
import { categorias, recientes, detalle, historial } from '../fase4/fixtures'

const raiz = join(__dirname, '../../..')
const leer = (f) => readFileSync(join(raiz, f), 'utf8')
const base = (extra = {}) => ({
  '/api/categories/': ok(categorias), '/api/offers/recent/': ok(recientes),
  '/api/products/63/': ok(detalle()), '/api/products/63/history/': ok(historial), ...extra,
})

describe('Tipografía', () => {
  it('T-DS-009 las familias del tema se empaquetan localmente (sin CDN) y se cargan al iniciar', () => {
    const main = leer('src/main.js')
    // Fase 7: el sistema Editorial Bento cambia las familias (T-EB-010); se mantiene la regla de empaquetado local.
    expect(main).toMatch(/@fontsource-variable\/newsreader/)
    expect(main).toMatch(/@fontsource-variable\/plus-jakarta-sans/)
    expect(leer('index.html')).not.toMatch(/fonts\.googleapis/)
  })
})

describe('Inicio', () => {
  it('T-DS-010 categorías como lista de enlaces navegable, no como chips sueltos', async () => {
    mockApi(base()); const { w } = await montarEn('/')
    const nav = w.find('nav[aria-label="Categorías"]')
    expect(nav.exists()).toBe(true)
    expect(nav.find('a[href="/categoria/9"]').exists()).toBe(true)
  })
  // Fase 7: la libreta pasa a tarjetas horizontales (T-EB-024); el contenido exigido es el mismo.
  it('T-DS-011 cada oferta reciente muestra producto, tienda, precio y fecha', async () => {
    mockApi(base()); const { w } = await montarEn('/')
    const fila = w.find('[data-testid="oferta-reciente"]')
    expect(fila.text()).toContain('Iluminador Skin Glow')
    expect(fila.text()).toContain('Aliss')
    expect(fila.text()).toContain('$9.75')
    expect(fila.text()).toMatch(/Consultado/)
  })
})

describe('Comparativa', () => {
  it('T-DS-012 la oferta que no es la mejor dice cuánto más cuesta (solo si es comparable)', async () => {
    mockApi(base()); const { w } = await montarEn('/producto/63')
    const ofertas = w.findAll('[data-testid="oferta"]')
    expect(ofertas[0].text()).not.toMatch(/por encima de la oferta más baja/)
    expect(ofertas[1].text()).toContain('$0.02 por encima de la oferta más baja')
  })
  it('T-DS-012 sin diferencia si la oferta no es comparable', async () => {
    const d = detalle()
    d.comparison.offers[1] = { ...d.comparison.offers[1], comparable: false, currency: 'EUR' }
    mockApi(base({ '/api/products/63/': ok(d) })); const { w } = await montarEn('/producto/63')
    expect(w.text()).not.toMatch(/por encima de la oferta más baja/)
  })
  it('T-DS-013 el nombre del producto encabeza la página, antes de imagen y ofertas', async () => {
    mockApi(base()); const { w } = await montarEn('/producto/63')
    const html = w.find('.detalle').html()
    expect(html.indexOf('<h1')).toBeLessThan(html.indexOf('detalle-info'))
    expect(html.indexOf('<h1')).toBeLessThan(html.indexOf('detalle-ofertas'))
  })
})

describe('Historial', () => {
  it('T-DS-014 las etiquetas de precio del eje no se montan sobre el área del gráfico', async () => {
    mockApi(base()); const { w } = await montarEn('/producto/63')
    const svg = w.find('svg[data-testid="grafico-historial"]')
    const izq = Number(svg.attributes('data-margen-izq'))
    expect(izq).toBeGreaterThanOrEqual(64)
    for (const t of svg.findAll('text.eje-precio')) {
      expect(t.attributes('text-anchor')).toBe('end')
      expect(Number(t.attributes('x'))).toBeLessThan(izq)
    }
  })
})
