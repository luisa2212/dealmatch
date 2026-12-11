// Formato honesto de precio, fecha y disponibilidad (RN-5, RN-8, RNF-09, DESIGN.md §4.3, §9).
// Convención monetaria provisional "$" hasta D-13.

const ZONA = 'America/Panama' // propuesta DESIGN.md §4.3
const MESES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']

export function formatPrecio(valor, moneda = 'USD') {
  if (valor === null || valor === undefined || valor === '') return null
  const n = Number(valor)
  if (!Number.isFinite(n)) return null
  const cifra = n.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
  return moneda === 'USD' ? `$${cifra}` : `${moneda} ${cifra}`
}

function partes(fecha) {
  const f = new Intl.DateTimeFormat('en-CA', {
    timeZone: ZONA, year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hourCycle: 'h23',
  }).formatToParts(fecha)
  const o = Object.fromEntries(f.map((p) => [p.type, p.value]))
  return { a: o.year, m: Number(o.month), d: Number(o.day), h: o.hour, min: o.minute }
}

export function formatFechaCorta(iso) {
  if (!iso) return ''
  const p = partes(new Date(iso))
  return `${p.d} ${MESES[p.m - 1]} ${p.a}`
}

export function formatConsultado(iso, ahora = new Date()) {
  if (!iso) return 'Fecha de consulta no disponible'
  const f = new Date(iso)
  if (Number.isNaN(f.getTime())) return 'Fecha de consulta no disponible'
  const p = partes(f)
  const h = partes(ahora)
  if (p.a === h.a && p.m === h.m && p.d === h.d) return `Consultado hoy, ${p.h}:${p.min}`
  return `Consultado el ${p.d} ${MESES[p.m - 1]} ${p.a}, ${p.h}:${p.min}`
}

const DISPONIBILIDAD = {
  disponible: 'Disponible según la tienda',
  agotado: 'Agotado según la tienda',
}
export function textoDisponibilidad(estado) {
  return DISPONIBILIDAD[estado] ?? 'Disponibilidad no confirmada'
}

const plural = (n, uno, varios) => `${n} ${n === 1 ? uno : varios}`
export const contarTiendas = (n) => plural(n, 'tienda', 'tiendas')
export const contarResultados = (n) => plural(n, 'resultado', 'resultados')
