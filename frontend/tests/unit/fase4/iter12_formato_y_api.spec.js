// Iteración 12 — formato honesto de precio, fecha y disponibilidad; errores de la API sin datos técnicos.
import { describe, it, expect, vi, afterEach } from 'vitest'
import { formatPrecio, formatConsultado, textoDisponibilidad, contarTiendas, contarResultados } from '@/services/formato'
import { pedir, ApiError, mensajeError } from '@/services/api'

describe('Formato (T-FE-022, T-FE-028, T-FE-066, T-FE-067)', () => {
  it('T-FE-028 precio USD con dos decimales y separador de miles (convención provisional D-13: "$")', () => {
    expect(formatPrecio('1299.9', 'USD')).toBe('$1,299.90')
    expect(formatPrecio('0.23', 'USD')).toBe('$0.23')
  })
  it('T-FE-028 otra moneda nunca se presenta como dólares (RNF-09)', () => {
    expect(formatPrecio('10', 'EUR')).toBe('EUR 10.00')
  })
  it('T-FE-026 sin precio no se inventa $0.00', () => {
    expect(formatPrecio(null, 'USD')).toBeNull()
  })
  it('T-FE-022 singular y plural de tiendas y resultados', () => {
    expect(contarTiendas(1)).toBe('1 tienda')
    expect(contarTiendas(3)).toBe('3 tiendas')
    expect(contarResultados(1)).toBe('1 resultado')
    expect(contarResultados(24)).toBe('24 resultados')
  })
  it('T-FE-066 fecha en español con hora de Panamá; "hoy" si es del mismo día; nunca "tiempo real"', () => {
    const ahora = new Date('2026-12-11T20:00:00Z')
    expect(formatConsultado('2026-12-10T14:40:00Z', ahora)).toBe('Consultado el 10 dic 2026, 09:40')
    expect(formatConsultado('2026-12-11T19:20:00Z', ahora)).toBe('Consultado hoy, 14:20')
    expect(formatConsultado('2019-09-18T17:00:00Z', ahora)).toBe('Consultado el 18 sep 2019, 12:00')
    expect(formatConsultado(null, ahora)).toBe('Fecha de consulta no disponible')
    for (const t of [formatConsultado('2026-12-11T19:20:00Z', ahora)]) expect(t).not.toMatch(/tiempo real|ahora/i)
  })
  it('T-FE-067 / RN-8 disponibilidad siempre atribuida a la tienda; desconocida nunca es "Agotado"', () => {
    expect(textoDisponibilidad('disponible')).toBe('Disponible según la tienda')
    expect(textoDisponibilidad('agotado')).toBe('Agotado según la tienda')
    expect(textoDisponibilidad('no_confirmado')).toBe('Disponibilidad no confirmada')
    expect(textoDisponibilidad(undefined)).toBe('Disponibilidad no confirmada')
  })
})

describe('Cliente de la API (T-FE-083, T-FE-085)', () => {
  afterEach(() => vi.restoreAllMocks())
  it('devuelve el JSON de /api/...', async () => {
    globalThis.fetch = vi.fn(async () => ({ ok: true, status: 200, json: async () => ({ a: 1 }) }))
    expect(await pedir('/categories/')).toEqual({ a: 1 })
    expect(globalThis.fetch.mock.calls[0][0]).toBe('/api/categories/')
  })
  it.each([
    [() => { throw new TypeError('Failed to fetch') }, 'red'],
    [async () => ({ ok: false, status: 503, json: async () => ({}) }), 'servidor'],
    [async () => ({ ok: false, status: 404, json: async () => ({ detail: 'x' }) }), 'no_encontrado'],
    [async () => ({ ok: false, status: 410, json: async () => ({ status: 'inactivo' }) }), 'inactivo'],
  ])('clasifica el fallo sin exponer códigos (%#)', async (impl, tipo) => {
    globalThis.fetch = vi.fn(impl)
    const e = await pedir('/products/1/').catch((x) => x)
    expect(e).toBeInstanceOf(ApiError)
    expect(e.tipo).toBe(tipo)
    const msg = mensajeError(e)
    expect(msg).not.toMatch(/\d{3}|\/api|json|error:|traceback|failed to fetch/i)
    expect(msg.length).toBeGreaterThan(10)
  })
})
