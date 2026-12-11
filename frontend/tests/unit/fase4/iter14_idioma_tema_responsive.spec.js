// Iteración 14 — idioma, tema y reglas responsive verificables sin navegador (RNF-01, RNF-02; T-RSP).
import { describe, it, expect } from 'vitest'
import { readFileSync, readdirSync, statSync } from 'node:fs'
import { join } from 'node:path'
import { vuetify } from '@/plugins/vuetify'
import { mockApi, ok, montarEn } from './helpers'
import { categorias, recientes } from './fixtures'

const raiz = join(__dirname, '../../..')
const archivos = (d) => readdirSync(d).flatMap((f) => (statSync(join(d, f)).isDirectory() ? archivos(join(d, f)) : [join(d, f)]))

describe('Idioma y tema', () => {
  it('T-RSP-010 el documento declara idioma es', () => {
    expect(readFileSync(join(raiz, 'index.html'), 'utf8')).toMatch(/<html lang="es">/)
  })
  it('T-RSP-009 un único tema claro, sin selector de modo oscuro', () => {
    expect(Object.keys(vuetify.theme.themes.value)).toContain('editorial-bento')
    expect(vuetify.theme.current.value.dark).toBe(false)
    const fuente = archivos(join(raiz, 'src')).filter((f) => /\.(vue|js)$/.test(f)).map((f) => readFileSync(f, 'utf8')).join('\n')
    expect(fuente).not.toMatch(/modo oscuro|toggleTheme|theme\.global\.name\.value\s*=/i)
  })
  it('T-RSP-008 textos visibles en español (sin cadenas típicas en inglés)', async () => {
    mockApi({ '/api/categories/': ok(categorias), '/api/offers/recent/': ok(recientes) })
    const { w } = await montarEn('/')
    expect(w.text()).not.toMatch(/\b(Search|Loading|Favorites|Home|Retry|No results|Best price|Visit store)\b/)
  })
  it('T-RSP-007 navegación compacta en móvil (botón de menú)', async () => {
    mockApi({ '/api/categories/': ok(categorias), '/api/offers/recent/': ok(recientes) })
    const { w } = await montarEn('/')
    expect(w.find('button[aria-label="Abrir menú"]').exists()).toBe(true)
  })
  it('T-DS-003 sin mayúsculas sostenidas por estilo en botones', () => {
    const css = archivos(join(raiz, 'src')).filter((f) => /\.(vue|js|css)$/.test(f)).map((f) => readFileSync(f, 'utf8')).join('\n')
    expect(css).toMatch(/text-transform:\s*none/)
  })
})
