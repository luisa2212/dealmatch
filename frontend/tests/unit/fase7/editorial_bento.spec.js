// Fase 7 — sistema de diseño "Editorial Bento" (docs/design/SISTEMA_DISENO_EDITORIAL_BENTO.md; DESIGN.md §17).
// El documento del cliente fija la dirección visual: estas pruebas verifican sus reglas comprobables sin navegador.
import { describe, it, expect } from 'vitest'
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { mount } from '@vue/test-utils'
import { mockApi, ok, montarEn, flushPromises } from '../fase4/helpers'
import { categorias, recientes, detalle, historial } from '../fase4/fixtures'
import { vuetify } from '@/plugins/vuetify'
import Mascota from '@/components/Mascota.vue'

const raiz = join(__dirname, '../../..')
const leer = (f) => readFileSync(join(raiz, f), 'utf8')
const css = () => leer('src/styles/editorial-bento.css')
const base = (extra = {}) => ({
  '/api/categories/': ok(categorias), '/api/offers/recent/': ok(recientes),
  '/api/products/63/': ok(detalle()), '/api/products/63/history/': ok(historial), ...extra,
})

describe('§2 Color: tokens del documento', () => {
  const TOKENS = {
    '--color-background': '#F8F7F4', '--color-surface': '#FFFFFF', '--color-surface-soft': '#F1EFEA',
    '--color-primary': '#146C43', '--color-primary-hover': '#0F5132', '--color-text': '#161917',
    '--color-muted': '#57534E', '--color-border': '#E6E3DC', '--color-success-bg': '#DCFCE7',
    '--color-success-text': '#146C43', '--color-warning': '#B45309', '--color-error': '#B91C1C',
  }
  it('T-EB-001 la hoja define los 12 tokens con su valor exacto', () => {
    const s = css()
    for (const [k, v] of Object.entries(TOKENS)) expect(s, k).toMatch(new RegExp(`${k}:\\s*${v}`, 'i'))
  })
  it('T-EB-002 el tema de Vuetify usa la misma paleta (fondo marfil, primario verde)', () => {
    const t = vuetify.theme.themes.value['editorial-bento']
    expect(t.dark).toBe(false)
    expect(t.colors.background.toUpperCase()).toBe('#F8F7F4')
    expect(t.colors.primary.toUpperCase()).toBe('#146C43')
    expect(vuetify.theme.global.name.value).toBe('editorial-bento')
  })
  it('T-EB-003 ya no queda la paleta Madriguera (beige apagado) en la interfaz', () => {
    expect(css()).not.toMatch(/#F1ECE4|#24694A|#B07D22/i)
  })
})

describe('§3 Tipografía', () => {
  it('T-EB-010 Newsreader (títulos) y Plus Jakarta Sans (interfaz) empaquetadas, sin CDN', () => {
    const m = leer('src/main.js')
    expect(m).toMatch(/@fontsource-variable\/newsreader/)
    expect(m).toMatch(/@fontsource-variable\/plus-jakarta-sans/)
    expect(m).not.toMatch(/literata|source-sans-3/)
    expect(css()).toMatch(/--font-display:\s*'Newsreader Variable'/)
    expect(css()).toMatch(/--font-sans:\s*'Plus Jakarta Sans Variable'/)
    expect(leer('index.html')).not.toMatch(/fonts\.googleapis/)
  })
  it('T-EB-011 precios y fechas con números tabulares', () => {
    expect(css()).toMatch(/\.t-precio[^{]*\{[^}]*tabular-nums/)
    expect(css()).toMatch(/\.t-meta[^{]*\{[^}]*tabular-nums/)
  })
  it('T-EB-012 ningún texto por debajo de 14 px', () => {
    const tamanos = [...css().matchAll(/(?:font-size:\s*|font:\s*\d+\s+)(\d+)px/g)].map((m) => Number(m[1]))
    expect(tamanos.length).toBeGreaterThan(5)
    expect(Math.min(...tamanos)).toBeGreaterThanOrEqual(14)
  })
})

describe('§4 Componentes', () => {
  it('T-EB-020 navbar translúcida con desenfoque y borde inferior', () => {
    expect(css()).toMatch(/\.encabezado\s*\{[^}]*backdrop-filter:\s*blur/)
    expect(css()).toMatch(/\.encabezado\s*\{[^}]*border-bottom:[^;]*var\(--color-border\)/)
  })
  it('T-EB-021 hero: buscador de 56 px y 3–4 búsquedas rápidas que llevan a resultados', async () => {
    mockApi(base()); const { w } = await montarEn('/')
    expect(css()).toMatch(/\.buscador input\s*\{[^}]*min-height:\s*56px/)
    const chips = w.findAll('[data-testid="busqueda-rapida"]')
    expect(chips.length).toBeGreaterThanOrEqual(3); expect(chips.length).toBeLessThanOrEqual(4)
    expect(chips[0].attributes('href')).toMatch(/^\/buscar\?q=/)
  })
  it('T-EB-022 categorías en bento: Supermercado y Electrónicos ocupan bloques grandes', async () => {
    mockApi(base()); const { w } = await montarEn('/')
    const bento = w.find('nav[aria-label="Categorías"] .bento')
    expect(bento.exists()).toBe(true)
    expect(bento.find('a[href="/categoria/9"]').classes()).toContain('bento-grande')
    expect(bento.find('a[href="/categoria/6"]').classes()).not.toContain('bento-grande')
    expect(css()).toMatch(/\.bento-bloque\s*\{[^}]*border-radius:\s*(16|18|20)px/)
  })
  it('T-EB-023 cada bloque bento tiene título serif, ícono y un dato útil real (de la API)', async () => {
    mockApi(base()); const { w } = await montarEn('/')
    const b = w.find('a[href="/categoria/6"]')
    expect(b.find('.bento-titulo').text()).toBe('Medicamentos')
    expect(b.find('svg.bento-icono').exists()).toBe(true)
    expect(b.text()).toContain('25 productos')
    expect(b.text()).toContain('120 precios comparados')
    expect(b.text()).not.toMatch(/hoy/) // captura única: no se dice "hoy"
  })
  it('T-EB-024 ofertas recientes en tarjetas horizontales con miniatura, tienda, fecha y precio', async () => {
    mockApi(base()); const { w } = await montarEn('/')
    const t = w.findAll('[data-testid="oferta-reciente"]')
    expect(t.length).toBe(2)
    expect(t[0].find('img').attributes('src')).toBe('https://cdn.example/glow.jpg')
    expect(t[0].find('img').attributes('alt')).toBe('Iluminador Skin Glow')
    expect(t[0].text()).toContain('Aliss'); expect(t[0].text()).toContain('$9.75'); expect(t[0].text()).toMatch(/Consultado/)
    expect(t[1].find('[data-testid="imagen-sustituta"]').exists()).toBe(true)
    expect(w.find('.libreta').exists()).toBe(false)
  })
  it('T-EB-025 la pastilla de ahorro solo aparece si el backend marcó el Mejor precio, y con texto', async () => {
    mockApi(base()); const { w } = await montarEn('/')
    const t = w.findAll('[data-testid="oferta-reciente"]')
    expect(t[0].find('.pastilla-ahorro').text()).toBe('Mejor precio')
    expect(t[1].find('.pastilla-ahorro').exists()).toBe(false)
  })
  it('T-EB-026 tarjeta: jerarquía imagen → marca/modelo → título → precio → pastilla de tiendas → fecha', async () => {
    mockApi(base({ '/api/products/?q=jbl': ok({ count: 1, page: 1, page_size: 20, num_pages: 1, state: 'ok',
      results: [{ id: 63, name: 'Bocina JBL Party Box 130', brand: 'JBL', model: 'X1', image: null, min_price: '319.97',
        currency: 'USD', price_checked_at: '2026-12-11T10:34:08+00:00', has_best_price: true, store_count: 2 }] }) }))
    const { w } = await montarEn('/buscar?q=jbl')
    const h = w.find('[data-testid="tarjeta"]').html()
    const orden = ['tarjeta-imagen', 'marca-modelo', '<h3', 't-precio', 'pastilla-tiendas', 't-fecha'].map((k) => h.indexOf(k))
    expect(orden.every((i) => i >= 0)).toBe(true)
    expect([...orden].sort((a, b) => a - b)).toEqual(orden)
    expect(w.find('.pastilla-tiendas').text()).toBe('Comparado en 2 tiendas')
  })
  it('T-EB-027 tarjeta: radio 16 px, borde del token y borde primario al pasar el cursor', () => {
    expect(css()).toMatch(/\.tarjeta\s*\{[^}]*border-radius:\s*16px/)
    expect(css()).toMatch(/\.tarjeta:hover\s*\{[^}]*border-color:\s*var\(--color-primary\)/)
  })
  it('T-EB-028 detalle: el Mejor precio se dice con una pastilla de texto, nunca solo con color', async () => {
    mockApi(base()); const { w } = await montarEn('/producto/63')
    const mejor = w.findAll('[data-testid="oferta"]')[0]
    expect(mejor.find('.pastilla-ahorro').text()).toBe('Mejor precio')
    expect(w.findAll('[data-testid="oferta"]')[1].find('.pastilla-ahorro').exists()).toBe(false)
  })
})

describe('§5 Mascota animada', () => {
  const montar = (props) => mount(Mascota, { props })
  it('T-EB-030 la mascota es un SVG en línea con lentes, lupa y ojos animables', () => {
    const w = montar({})
    expect(w.find('svg.mascota').exists()).toBe(true)
    for (const id of ['lentes', 'lupa', 'ojos']) expect(w.find(`[data-parte="${id}"]`).exists(), id).toBe(true)
    expect(w.find('svg').attributes('aria-hidden')).toBe('true')
  })
  it('T-EB-031 estados reposo, atento, buscando y confundido; confundido muestra un signo de interrogación', () => {
    for (const e of ['reposo', 'atento', 'buscando', 'confundido']) expect(montar({ estado: e }).find('svg').attributes('data-estado')).toBe(e)
    expect(montar({ estado: 'confundido' }).find('[data-parte="duda"]').exists()).toBe(true)
    expect(montar({ estado: 'reposo' }).find('[data-parte="duda"]').exists()).toBe(false)
  })
  it('T-EB-032 al enfocar el buscador del hero, el topo pasa a "atento"; al salir, vuelve a "reposo"', async () => {
    mockApi(base()); const { w } = await montarEn('/')
    const svg = () => w.find('.hero svg.mascota')
    expect(svg().attributes('data-estado')).toBe('reposo')
    await w.find('.hero input[type="search"]').trigger('focus'); await flushPromises()
    expect(svg().attributes('data-estado')).toBe('atento')
    await w.find('.hero input[type="search"]').trigger('blur'); await flushPromises()
    expect(svg().attributes('data-estado')).toBe('reposo')
  })
  it('T-EB-033 cargando muestra el topo buscando; vacío lo muestra confundido', async () => {
    mockApi(base({ '/api/products/?q=zzz': ok({ count: 0, page: 1, page_size: 20, num_pages: 1, state: 'sin_resultados', results: [] }) }))
    const { w } = await montarEn('/buscar?q=zzz')
    expect(w.find('.estado-vacio svg.mascota').attributes('data-estado')).toBe('confundido')
    expect(leer('src/components/EstadoVista.vue')).toMatch(/estado="buscando"/)
  })
  it('T-EB-034 prefers-reduced-motion desactiva las animaciones de la mascota y las transiciones', () => {
    const s = css()
    const bloque = s.slice(s.indexOf('@media (prefers-reduced-motion: reduce)'))
    expect(bloque).toMatch(/\.mascota[^{]*\{[^}]*animation:\s*none/)
    expect(bloque).toMatch(/transition:\s*none/)
  })
})

describe('§6 Accesibilidad', () => {
  it('T-EB-040 foco visible en color primario y objetivos táctiles de 44 px', () => {
    expect(css()).toMatch(/:focus-visible\s*\{[^}]*outline:[^;]*var\(--color-primary\)/)
    expect(css()).toMatch(/min-height:\s*44px/)
  })
  it('T-EB-041 el logotipo usa la serif del sistema y el fondo claro nuevo', () => {
    expect(readFileSync(join(raiz, 'public/marca/logo-horizontal.svg'), 'utf8')).toMatch(/font-family="Newsreader/)
    expect(readFileSync(join(raiz, 'public/marca/logo-horizontal-fondo-claro.svg'), 'utf8')).toMatch(/<rect[^>]+fill="#F8F7F4"/)
  })
})
