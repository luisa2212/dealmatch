// Iteración 16 — Identidad visual (docs/tdd/08 §2–§3, DESIGN.md §7). Solo los criterios AUTOMATIZABLES (A).
// Los criterios de revisión humana (T-VIS-001…010, 020…024) quedan en docs/design/IDENTIDAD_VISUAL.md.
import { describe, it, expect } from 'vitest'
import { readFileSync, existsSync } from 'node:fs'
import { resolve } from 'node:path'
import { mount } from '@vue/test-utils'
import { createPinia } from 'pinia'
import App from '@/App.vue'
import { vuetify } from '@/plugins/vuetify'
import { router } from '@/router'

const RAIZ = resolve(__dirname, '../../..')
const MARCA = resolve(RAIZ, 'public/marca')
const leer = (f) => readFileSync(resolve(MARCA, f), 'utf8')
const ENTREGABLES = {
  'topo-color.svg': 'Mascota principal a color',
  'topo-mono.svg': 'Mascota monocromática',
  'logo-horizontal.svg': 'Logotipo horizontal',
  'logo-compacto.svg': 'Versión compacta',
  'favicon.svg': 'Icono / favicón',
}
const PALETA = ['#2E221C', '#6F5444', '#B07D22', '#D9A79A', '#FFFFFF', '#F1ECE4', '#F8F7F4', 'NONE', 'CURRENTCOLOR']

function colores(svg) {
  return [...svg.matchAll(/(?:fill|stroke)="([^"]+)"/g)].map((m) => m[1].toUpperCase())
}

describe('T-VIS-020…025 entregables existen y siguen la dirección del brief', () => {
  it.each(Object.entries(ENTREGABLES))('%s existe, es SVG válido y tiene título accesible', (f) => {
    expect(existsSync(resolve(MARCA, f))).toBe(true)
    const s = leer(f)
    expect(s).toMatch(/^<svg[^>]+xmlns="http:\/\/www\.w3\.org\/2000\/svg"/)
    expect(s).toMatch(/viewBox="[\d. ]+"/)
    expect(s).toMatch(/<title>[^<]+<\/title>/)
  })

  it('T-VIS-006/007: color plano, sin degradados, filtros ni imágenes incrustadas (no 3D ni fotográfico)', () => {
    for (const f of Object.keys(ENTREGABLES)) {
      const s = leer(f)
      expect(s, f).not.toMatch(/<(linearGradient|radialGradient|filter|image|pattern)\b/)
    }
  })

  it('T-VIS-009: solo la paleta cálida de DESIGN.md §7 (sin colores nuevos)', () => {
    for (const f of Object.keys(ENTREGABLES)) {
      for (const c of colores(leer(f))) expect(PALETA, `${f}: ${c}`).toContain(c)
    }
  })

  it('T-VIS-021: la versión mono usa un único color de tinta', () => {
    const tintas = new Set(colores(leer('topo-mono.svg')).filter((c) => !['NONE', '#FFFFFF'].includes(c)))
    expect(tintas.size).toBe(1)
  })

  it('T-VIS-002/003: lentes y lupa están en todas las versiones con mascota (grupos con nombre)', () => {
    for (const f of ['topo-color.svg', 'topo-mono.svg', 'logo-horizontal.svg', 'logo-compacto.svg']) {
      const s = leer(f)
      expect(s, f).toContain('id="lentes"')
      expect(s, f).toContain('id="lupa"')
    }
    expect(leer('favicon.svg')).toContain('id="lentes"') // el favicón es la cara: lentes sí, lupa no hace falta
  })

  it('T-VIS-010/022: el logotipo horizontal contiene el texto DealMatch', () => {
    expect(leer('logo-horizontal.svg')).toMatch(/>DealMatch</)
  })

  it('T-VIS-025: variante sobre fondo claro y transparente', () => {
    expect(existsSync(resolve(MARCA, 'logo-horizontal-fondo-claro.svg'))).toBe(true)
    expect(leer('logo-horizontal-fondo-claro.svg')).toMatch(/<rect[^>]+fill="#F8F7F4"/) // fase 7: fondo marfil
    expect(leer('logo-horizontal.svg')).not.toMatch(/<rect[^>]+width="100%"/) // transparente: sin fondo
  })
})

describe('T-VIS-030…033 integración en la aplicación', () => {
  async function montar() {
    router.push('/')
    await router.isReady()
    return mount(App, { global: { plugins: [vuetify, router, createPinia()] } })
  }

  it('T-VIS-030: el encabezado usa el logotipo horizontal con alt "DealMatch"', async () => {
    const w = await montar()
    const img = w.find('header img.logo-horizontal')
    expect(img.exists()).toBe(true)
    expect(img.attributes('src')).toBe('/marca/logo-horizontal.svg')
    expect(img.attributes('alt')).toBe('DealMatch')
  })

  it('T-VIS-032: en móvil el encabezado usa la versión compacta (picture con media query)', async () => {
    const w = await montar()
    const fuente = w.find('header picture source')
    expect(fuente.exists()).toBe(true)
    expect(fuente.attributes('srcset')).toBe('/marca/logo-compacto.svg')
    expect(fuente.attributes('media')).toMatch(/max-width:\s*600px/)
  })

  it('T-VIS-031: index.html declara favicón SVG, PNG 32 y apple-touch-icon, y los archivos existen', () => {
    const html = readFileSync(resolve(RAIZ, 'index.html'), 'utf8')
    for (const [rel, href] of [['icon', '/marca/favicon.svg'], ['icon', '/marca/favicon-32.png'],
      ['apple-touch-icon', '/marca/apple-touch-icon.png']]) {
      expect(html).toContain(`rel="${rel}"`)
      expect(html).toContain(`href="${href}"`)
      expect(existsSync(resolve(RAIZ, 'public', href.slice(1)))).toBe(true)
    }
  })

  it('T-VIS-033: el texto del logotipo usa tinta, con contraste ≥ 4.5:1 sobre papel y tierra', () => {
    const s = leer('logo-horizontal.svg')
    expect(s).toMatch(/<text[^>]+fill="#2E221C"/)
    const lum = (hex) => {
      const c = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255)
        .map((v) => (v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4))
      return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    }
    const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((m, n) => n - m); return (x + 0.05) / (y + 0.05) }
    expect(ratio('#2E221C', '#FFFFFF')).toBeGreaterThanOrEqual(4.5)
    expect(ratio('#2E221C', '#F1ECE4')).toBeGreaterThanOrEqual(4.5)
  })

  it('PNG del favicón tienen canal alfa real (T-VIS-025) y el tamaño declarado', () => {
    for (const [f, tam] of [['favicon-32.png', 32], ['favicon-16.png', 16], ['apple-touch-icon.png', 180], ['icono-512.png', 512]]) {
      const b = readFileSync(resolve(MARCA, f))
      expect(b.subarray(1, 4).toString()).toBe('PNG')
      expect(b.readUInt32BE(16)).toBe(tam)
      expect(b.readUInt32BE(20)).toBe(tam)
      expect([4, 6]).toContain(b[25]) // tipo de color con alfa
    }
  })
})
