// Iteración 0 — humo del frontend: la app monta con Vuetify y en español (RNF-02).
import { describe, it, expect } from 'vitest'
import { mount } from '@vue/test-utils'
import App from '@/App.vue'
import { vuetify } from '@/plugins/vuetify'
import { router } from '@/router'
import { createPinia } from 'pinia'

describe('Iteración 0 — esqueleto frontend', () => {
  it('monta App con Vuetify y router', async () => {
    router.push('/')
    await router.isReady()
    const wrapper = mount(App, { global: { plugins: [vuetify, router, createPinia()] } })
    expect(wrapper.find('.v-application').exists()).toBe(true)
  })

  it('Vuetify configurado en español y tema claro (RNF-02, DESIGN.md)', () => {
    expect(vuetify.locale.current.value).toBe('es')
    expect(vuetify.theme.global.name.value).toBe('editorial-bento')
  })
})
