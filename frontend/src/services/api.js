// Cliente de la API pública (docs/api/API_PUBLICA.md). Los mensajes al usuario nunca
// incluyen códigos, rutas ni JSON (UI §8, T-FE-085).

export class ApiError extends Error {
  constructor(tipo) {
    super(tipo)
    this.tipo = tipo // red | servidor | no_encontrado | inactivo | solicitud
  }
}

export async function pedir(ruta, params = {}) {
  const qs = new URLSearchParams(Object.entries(params).filter(([, v]) => v !== undefined && v !== null && v !== '')).toString()
  const url = `/api${ruta}${qs ? `?${qs}` : ''}`
  let r
  try {
    r = await fetch(url, { headers: { Accept: 'application/json' } })
  } catch {
    throw new ApiError('red')
  }
  if (r.ok) return r.json()
  if (r.status === 410) throw new ApiError('inactivo')
  if (r.status === 404) throw new ApiError('no_encontrado')
  if (r.status >= 500) throw new ApiError('servidor')
  throw new ApiError('solicitud')
}

const MENSAJES = {
  red: 'No pudimos conectar. Revisa tu conexión e inténtalo de nuevo.',
  servidor: 'No pudimos cargar la información en este momento. Inténtalo de nuevo.',
  no_encontrado: 'No encontramos lo que buscas.',
  inactivo: 'Este producto ya no está disponible.',
  solicitud: 'No pudimos completar la búsqueda. Revisa lo que escribiste.',
}
export const mensajeError = (e) => MENSAJES[e?.tipo] ?? MENSAJES.servidor

export const api = {
  categorias: () => pedir('/categories/'),
  productosDeCategoria: (id, p) => pedir(`/categories/${id}/products/`, p),
  buscar: (p) => pedir('/products/', p),
  producto: (id) => pedir(`/products/${id}/`),
  historial: (id) => pedir(`/products/${id}/history/`),
  recientes: () => pedir('/offers/recent/'),
}
