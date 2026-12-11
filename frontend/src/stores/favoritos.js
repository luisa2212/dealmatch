// Favoritos locales (RF-12): solo identificadores y fecha de alta, en este navegador; sin servidor.
import { defineStore } from 'pinia'

export const CLAVE = 'dealmatch.favoritos'
const VERSION = 1

function leer() {
  try {
    const v = JSON.parse(localStorage.getItem(CLAVE))
    if (v && v.version === VERSION && Array.isArray(v.ids)) {
      const ids = [...new Set(v.ids.filter((x) => Number.isInteger(x)))]
      return { ids, agregados: typeof v.agregados === 'object' && v.agregados ? v.agregados : {} }
    }
  } catch { /* contenido corrupto: se reinicia (T-FAV-007) */ }
  return { ids: [], agregados: {} }
}

export const useFavoritos = defineStore('favoritos', {
  state: () => ({ ...leer(), aviso: null }),
  getters: {
    total: (s) => s.ids.length,
    es: (s) => (id) => s.ids.includes(Number(id)),
  },
  actions: {
    guardar() {
      try {
        localStorage.setItem(CLAVE, JSON.stringify({ version: VERSION, ids: this.ids, agregados: this.agregados }))
        this.aviso = null
      } catch {
        this.aviso = 'Los favoritos no pueden guardarse en este navegador.'
      }
    },
    agregar(id) {
      id = Number(id)
      if (this.ids.includes(id)) return
      this.ids.push(id)
      this.agregados[id] = new Date().toISOString()
      this.guardar()
    },
    quitar(id) {
      id = Number(id)
      this.ids = this.ids.filter((x) => x !== id)
      delete this.agregados[id]
      this.guardar()
    },
    alternar(id) {
      this.es(id) ? this.quitar(id) : this.agregar(id)
    },
  },
})
