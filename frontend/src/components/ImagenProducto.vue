<!-- Imagen con sustituta (T-FE-025): si falta o falla, nunca un icono roto. -->
<template>
  <img v-if="src && !fallo" :src="src" :alt="alt" loading="lazy" @error="fallo = true" />
  <div v-else class="imagen-sustituta" data-testid="imagen-sustituta" role="img" :aria-label="alt ? `Imagen no disponible: ${alt}` : 'Imagen no disponible'">
    <IconoCategoria :slug="categoriaSlug" />
    <span aria-hidden="true">Sin imagen</span>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import IconoCategoria from './IconoCategoria.vue'
const props = defineProps({ src: String, alt: { type: String, default: '' }, categoriaSlug: { type: String, default: '' } })
const fallo = ref(false)
watch(() => props.src, () => { fallo.value = false })
</script>
