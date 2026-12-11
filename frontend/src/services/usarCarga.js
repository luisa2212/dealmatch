// Estados de interfaz (UI §8): cargando, datos, vacío, error recuperable.
import { ref } from 'vue'
import { ApiError } from './api'

export function usarCarga(funcion) {
  const cargando = ref(false)
  const error = ref(null)
  const datos = ref(null)
  async function cargar(...args) {
    cargando.value = true
    error.value = null
    try {
      datos.value = await funcion(...args)
    } catch (e) {
      error.value = e instanceof ApiError ? e : new ApiError('servidor')
      datos.value = null
    } finally {
      cargando.value = false
    }
  }
  return { cargando, error, datos, cargar }
}
