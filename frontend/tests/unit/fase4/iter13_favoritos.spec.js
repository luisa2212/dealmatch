// Iteración 13 — favoritos locales (RF-12, UI §5; T-FAV-001…012).
import { describe, it, expect, beforeEach, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import { useFavoritos, CLAVE } from '@/stores/favoritos'
import { mockApi, ok, montarEn, flushPromises } from './helpers'
import { categorias, tarjeta, pagina, detalle, historial, recientes } from './fixtures'

beforeEach(() => { localStorage.clear(); document.body.innerHTML = ''; vi.restoreAllMocks(); setActivePinia(createPinia()) })

describe('Almacén de favoritos', () => {
  it('T-FAV-001/002 guarda y quita en el almacenamiento local', () => {
    const f = useFavoritos()
    f.alternar(63)
    expect(JSON.parse(localStorage.getItem(CLAVE)).ids).toEqual([63])
    f.alternar(63)
    expect(JSON.parse(localStorage.getItem(CLAVE)).ids).toEqual([])
  })
  it('T-FAV-003 persiste al recargar (nueva instancia)', () => {
    useFavoritos().alternar(5)
    setActivePinia(createPinia())
    expect(useFavoritos().es(5)).toBe(true)
  })
  it('T-FAV-004 no hace llamadas al servidor', () => {
    globalThis.fetch = vi.fn()
    useFavoritos().alternar(5)
    expect(globalThis.fetch).not.toHaveBeenCalled()
  })
  it('T-FAV-007 contenido corrupto o antiguo no rompe la app y se reinicia', () => {
    localStorage.setItem(CLAVE, '{no es json')
    expect(useFavoritos().ids).toEqual([])
    setActivePinia(createPinia()); localStorage.setItem(CLAVE, JSON.stringify([1, 2]))
    expect(useFavoritos().ids).toEqual([])
  })
  it('T-FAV-008 almacenamiento bloqueado: se informa sin error técnico', () => {
    vi.spyOn(Storage.prototype, 'setItem').mockImplementation(() => { throw new Error('QuotaExceededError') })
    const f = useFavoritos()
    expect(() => f.alternar(1)).not.toThrow()
    expect(f.aviso).toBe('Los favoritos no pueden guardarse en este navegador.')
  })
  it('T-FAV-009 el mismo producto aparece una sola vez', () => {
    const f = useFavoritos(); f.agregar(7); f.agregar(7)
    expect(f.ids).toEqual([7])
  })
  it('T-FAV-012 solo se guardan identificadores (y fecha de alta), sin datos personales', () => {
    useFavoritos().agregar(7)
    const guardado = JSON.parse(localStorage.getItem(CLAVE))
    expect(Object.keys(guardado).sort()).toEqual(['agregados', 'ids', 'version'])
    expect(Object.keys(guardado.agregados)).toEqual(['7'])
    expect(Number.isNaN(Date.parse(guardado.agregados[7]))).toBe(false)
  })
})

describe('Vista Favoritos', () => {
  const api = () => mockApi({
    '/api/categories/': ok(categorias), '/api/offers/recent/': ok(recientes),
    '/api/products/63/': ok(detalle()), '/api/products/63/history/': ok(historial),
    '/api/products/99/': { status: 410, body: { status: 'inactivo' } },
    '/api/products/98/': { status: 404, body: {} },
  })
  it('T-FAV-010 sin favoritos: estado vacío comprensible', async () => {
    api(); const { w } = await montarEn('/favoritos')
    expect(w.text()).toContain('Aún no tienes favoritos')
  })
  it('T-FAV-005 lista los guardados con datos actuales desde la API', async () => {
    useFavoritos().agregar(63)
    const llamadas = api(); const { w } = await montarEn('/favoritos')
    expect(llamadas).toContain('/api/products/63/')
    expect(w.text()).toContain('Bocina JBL Party Box 130'); expect(w.text()).toContain('$319.97')
    expect(w.text()).toContain('Se guardan en este navegador')
  })
  it('T-FAV-006 producto inactivo o inexistente: estado propio y opción de quitarlo', async () => {
    useFavoritos().agregar(99); useFavoritos().agregar(98)
    api(); const { w } = await montarEn('/favoritos')
    expect(w.findAll('[data-testid="favorito-no-disponible"]').length).toBe(2)
    expect(w.text()).toContain('Este producto ya no está disponible')
    await w.findAll('button').find((b) => b.text() === 'Quitar de favoritos').trigger('click'); await flushPromises()
    expect(useFavoritos().ids.length).toBe(1)
  })
  it('T-FAV-011 estado compartido: marcar en el detalle se refleja en el encabezado', async () => {
    api(); const { w } = await montarEn('/producto/63')
    await w.find('button[data-testid="favorito"]').trigger('click'); await flushPromises()
    expect(useFavoritos().es(63)).toBe(true)
    expect(w.find('[data-testid="contador-favoritos"]').text()).toBe('1')
  })
})
