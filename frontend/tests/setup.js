// jsdom no implementa ResizeObserver; Vuetify lo usa en el layout.
globalThis.ResizeObserver ??= class {
  observe() {}
  unobserve() {}
  disconnect() {}
}
window.scrollTo = () => {}
