// Fase 8 — "Explora por categoría" en bento 3×2 con escenario central del topo
// (docs/design/BENTO_ESCENARIO_TOPO.md, texto del cliente del 11-12-2026).
import { describe, it, expect } from 'vitest'
import { readFileSync, existsSync } from 'node:fs'
import { join } from 'node:path'
import { mockApi, ok, montarEn } from '../fase4/helpers'
import { recientes } from '../fase4/fixtures'

const raiz = join(__dirname, '../../..')
const css = () => readFileSync(join(raiz, 'src/styles/editorial-bento.css'), 'utf8')
const cat = (id, name, slug, extra = {}) => ({
  id, name, slug, product_count: 25, offer_count: 50, currency: 'USD',
  min_price: '2.89', max_savings_pct: 22,
  preview: [{ id: id * 10, name: `${name} 1`, image: `https://cdn.example/${slug}1.jpg` },
            { id: id * 10 + 1, name: `${name} 2`, image: `https://cdn.example/${slug}2.jpg` }], ...extra,
})
// La API devuelve las categorías en orden alfabético; la interfaz fija el orden del bento.
const CATS = { results: [
  cat(9, 'Electrónicos', 'electronicos'), cat(8, 'Hogar', 'hogar'),
  cat(7, 'Maquillaje', 'maquillaje', { max_savings_pct: 4 }),
  cat(6, 'Medicamentos', 'medicamentos', { preview: [], max_savings_pct: null }),
  cat(5, 'Supermercado', 'supermercado', { min_price: null }),
] }
const montar = async () => { mockApi({ '/api/categories/': ok(CATS), '/api/offers/recent/': ok(recientes) }); return (await montarEn('/')).w }
const celdas = (w) => w.findAll('nav[aria-label="Categorías"] .bento > *')

describe('§1 Geometría 3×2 sin huecos', () => {
  it('T-EB-101 seis celdas en orden: Electrónicos, escenario, Supermercado, Hogar, Maquillaje, Medicamentos', async () => {
    const c = celdas(await montar())
    expect(c.length).toBe(6)
    expect(c[1].attributes('data-testid')).toBe('escenario-topo')
    expect([0, 2, 3, 4, 5].map((i) => c[i].find('.bento-titulo').text()))
      .toEqual(['Electrónicos', 'Supermercado', 'Hogar', 'Maquillaje', 'Medicamentos'])
  })
  it('T-EB-102 rejilla 3 columnas en escritorio, 2 en tableta, 1 en móvil; bloques de 210px y radio 16px', () => {
    const s = css()
    expect(s).toMatch(/\.bento\s*\{[^}]*grid-template-columns:\s*repeat\(3,\s*minmax\(0,\s*1fr\)\)/)
    expect(s).toMatch(/@media[^{]*max-width:\s*1023px[^{]*\{[^@]*\.bento\s*\{[^}]*repeat\(2/)
    expect(s).toMatch(/@media[^{]*max-width:\s*599px[^{]*\{[^@]*\.bento\s*\{[^}]*grid-template-columns:\s*1fr/)
    expect(s).toMatch(/\.bento-bloque\s*\{[^}]*min-height:\s*210px/)
    expect(s).toMatch(/\.bento-bloque\s*\{[^}]*border-radius:\s*16px/)
    expect(s).not.toMatch(/bento-grande/)
  })
})

describe('§2 Escenario del topo', () => {
  it('T-EB-103 por defecto: topo principal y total real de precios, sin "hoy"', async () => {
    const w = await montar(); const e = w.find('[data-testid="escenario-topo"]')
    expect(e.attributes('data-estado')).toBe('reposo')
    expect(e.text()).toContain('Explora precios reales en Panamá')
    expect(e.text()).toContain('250 precios comparados') // 5 × 50, suma de la API
    expect(e.text()).not.toMatch(/hoy/)
    expect(e.find('[aria-live="polite"]').exists()).toBe(true)
  })
  it('T-EB-104 hover o foco en una categoría cambia ilustración y resumen con el ahorro real', async () => {
    const w = await montar(); const e = () => w.find('[data-testid="escenario-topo"]')
    await w.find('a[href="/categoria/9"]').trigger('mouseenter')
    expect(e().attributes('data-estado')).toBe('electronicos')
    expect(e().find('img.escenario-topo-img').attributes('src')).toBe('/topo/electronicos.webp')
    expect(e().text()).toContain('Electrónicos · Ahorra hasta 22% comparando tiendas')
    await w.find('a[href="/categoria/9"]').trigger('mouseleave')
    await w.find('a[href="/categoria/7"]').trigger('focus')
    expect(e().attributes('data-estado')).toBe('maquillaje')
    expect(e().text()).toContain('Ahorra hasta 4%')
    await w.find('a[href="/categoria/7"]').trigger('blur')
    expect(e().attributes('data-estado')).toBe('reposo')
  })
  it('T-EB-105 sin ahorro calculable no se inventa un porcentaje', async () => {
    const w = await montar()
    await w.find('a[href="/categoria/6"]').trigger('mouseenter')
    const t = w.find('[data-testid="escenario-topo"]').text()
    expect(t).toContain('Medicamentos'); expect(t).not.toMatch(/%/)
  })
  it('T-EB-106 existen las 5 ilustraciones y cada efecto; movimiento reducido las apaga', () => {
    for (const s of ['electronicos', 'supermercado', 'hogar', 'maquillaje', 'medicamentos'])
      expect(existsSync(join(raiz, `public/topo/${s}.webp`)), s).toBe(true)
    const s = css()
    for (const k of ['onda', 'deslizar', 'halo', 'destello', 'pulso']) expect(s, k).toMatch(new RegExp(`@keyframes\\s+topo-${k}`))
    expect(s).toMatch(/prefers-reduced-motion:\s*reduce[^{]*\{[^@]*\.escenario[^}]*(animation|transition):\s*none/)
  })
})

describe('§3 Tarjetas con productos reales', () => {
  it('T-EB-107 sin íconos genéricos; encabezado serif, conteos reales y flecha', async () => {
    const w = await montar(); const b = w.find('a[href="/categoria/9"]')
    expect(b.find('svg.bento-icono').exists()).toBe(false)
    expect(b.text()).toContain('25 productos · 50 precios')
    expect(b.find('.bento-flecha').text()).toBe('→')
    expect(b.find('.bento-flecha').attributes('aria-hidden')).toBe('true')
  })
  it('T-EB-108 hasta 3 miniaturas reales de la API y pastilla "Desde" con el precio de entrada', async () => {
    const w = await montar(); const b = w.find('a[href="/categoria/9"]')
    const imgs = b.findAll('.bento-miniatura img')
    expect(imgs.length).toBe(2)
    expect(imgs[0].attributes('src')).toBe('https://cdn.example/electronicos1.jpg')
    expect(imgs[0].attributes('alt')).toBe('Electrónicos 1')
    expect(b.find('.bento-desde').text()).toBe('Desde $2.89')
  })
  it('T-EB-109 sin miniaturas o sin precio no se dibujan marcos vacíos ni precios inventados', async () => {
    const w = await montar()
    expect(w.find('a[href="/categoria/6"]').findAll('.bento-miniatura').length).toBe(0)
    expect(w.find('a[href="/categoria/5"]').find('.bento-desde').exists()).toBe(false)
  })
})
