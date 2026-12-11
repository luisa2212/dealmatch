import { vi } from 'vitest'
import { mount, flushPromises } from '@vue/test-utils'
import { createRouter, createMemoryHistory } from 'vue-router'
import { createPinia, setActivePinia } from 'pinia'
import { vuetify } from '@/plugins/vuetify'
import { routes } from '@/router'
import App from '@/App.vue'

/** Simula la API: mapa "ruta?query" o "ruta" -> {status, body} | Error | función. */
export function mockApi(mapa) {
  const llamadas = []
  globalThis.fetch = vi.fn(async (url) => {
    const u = new URL(url, 'http://localhost')
    llamadas.push(u.pathname + u.search)
    let r = mapa[u.pathname + u.search] ?? mapa[u.pathname]
    if (typeof r === 'function') r = r(u)
    if (r instanceof Error) throw r
    if (!r) r = { status: 404, body: { detail: 'No encontrado.' } }
    return { ok: r.status < 400, status: r.status, json: async () => r.body }
  })
  return llamadas
}

export const ok = (body) => ({ status: 200, body })

export async function montarEn(ruta) {
  const router = createRouter({ history: createMemoryHistory(), routes })
  const pinia = createPinia()
  setActivePinia(pinia)
  router.push(ruta)
  await router.isReady()
  const w = mount(App, { global: { plugins: [vuetify, router, pinia] }, attachTo: document.body })
  await flushPromises()
  return { w, router, pinia }
}

export { flushPromises }
