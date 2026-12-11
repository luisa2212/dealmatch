// Iteración 12 — tarjeta de producto (RF-03, RF-04, UI §3; T-FE-020…028).
import { describe, it, expect, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import { createRouter, createMemoryHistory } from 'vue-router'
import { createPinia, setActivePinia } from 'pinia'
import { vuetify } from '@/plugins/vuetify'
import { routes } from '@/router'
import TarjetaProducto from '@/components/TarjetaProducto.vue'
import { tarjeta } from './fixtures'

let router, pinia
beforeEach(() => {
  localStorage.clear()
  router = createRouter({ history: createMemoryHistory(), routes })
  pinia = createPinia(); setActivePinia(pinia)
})
const montar = (p) => mount(TarjetaProducto, { props: { producto: p }, global: { plugins: [vuetify, router, pinia] } })

describe('Tarjeta de producto', () => {
  it('T-FE-020 imagen, nombre y precio con moneda', () => {
    const w = montar(tarjeta())
    expect(w.find('img').attributes('src')).toBe('https://cdn.example/jbl.jpg')
    expect(w.text()).toContain('Bocina JBL Party Box 130')
    expect(w.text()).toContain('$319.97')
  })
  it('T-FE-021 marca y modelo si existen; nunca "undefined"/"null"', () => {
    expect(montar(tarjeta()).text()).toContain('JBL, JBLPB130BLKAM')
    const t = montar(tarjeta({ brand: null, model: null })).text()
    expect(t).not.toMatch(/undefined|null/)
    expect(montar(tarjeta({ brand: null, model: null })).find('[data-testid="marca-modelo"]').exists()).toBe(false)
  })
  it('T-FE-022 cantidad de tiendas con singular/plural', () => {
    expect(montar(tarjeta({ store_count: 2 })).text()).toContain('2 tiendas')
    expect(montar(tarjeta({ store_count: 1 })).text()).toContain('1 tienda')
    expect(montar(tarjeta({ store_count: 1 })).text()).not.toContain('1 tiendas')
  })
  it('T-FE-023 lente "Mejor precio" solo cuando el backend lo indica', () => {
    expect(montar(tarjeta()).find('[aria-label^="Mejor precio"]').exists()).toBe(true)
    expect(montar(tarjeta({ has_best_price: false })).find('[aria-label^="Mejor precio"]').exists()).toBe(false)
  })
  it('T-FE-024 enlaza al detalle', () => {
    expect(montar(tarjeta()).find('a[href="/producto/63"]').exists()).toBe(true)
  })
  it('T-FE-025 sin imagen: sustituta, sin icono roto', () => {
    const w = montar(tarjeta({ image: null }))
    expect(w.find('img').exists()).toBe(false)
    expect(w.find('[data-testid="imagen-sustituta"]').attributes('aria-label')).toBe('Imagen no disponible')
  })
  it('T-FE-026 sin precio: "Precio no disponible", nunca $0.00', () => {
    const t = montar(tarjeta({ min_price: null, has_best_price: false })).text()
    expect(t).toContain('Precio no disponible')
    expect(t).not.toContain('$0.00')
  })
  it('T-FE-027 botón de favorito accesible, fuera del enlace, con estado', async () => {
    const w = montar(tarjeta())
    const b = w.find('button[data-testid="favorito"]')
    expect(b.attributes('aria-label')).toBe('Guardar en favoritos')
    expect(b.element.closest('a')).toBeNull()
    await b.trigger('click')
    expect(b.attributes('aria-pressed')).toBe('true')
    expect(b.attributes('aria-label')).toBe('Quitar de favoritos')
  })
  it('RN-5 la tarjeta muestra la fecha de consulta del precio', () => {
    expect(montar(tarjeta()).text()).toMatch(/Consultado/)
  })
})
