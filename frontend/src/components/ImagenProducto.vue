<!-- Imagen con sustituta (T-FE-025): si falta o falla, nunca un icono roto. -->
<template>
  <img v-if="src && !fallo" :src="src" :alt="alt" loading="lazy" @error="fallo = true" />
  <div v-else class="imagen-sustituta" data-testid="imagen-sustituta" role="img" :aria-label="alt ? `Imagen no disponible: ${alt}` : 'Imagen no disponible'">
    <svg viewBox="0 0 24 24" width="40" height="40" aria-hidden="true">
      <rect x="3" y="3" width="18" height="18" rx="3" fill="none" stroke="currentColor" stroke-width="1.5" />
      <circle cx="8" cy="8" r="1.5" fill="currentColor" />
      <path d="m4 18 5-5 3 3 4-6 4 8" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" />
    </svg>
    <span aria-hidden="true">Sin imagen</span>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
const props = defineProps({ src: String, alt: { type: String, default: '' } })
const fallo = ref(false)
watch(() => props.src, () => { fallo.value = false })
</script>
