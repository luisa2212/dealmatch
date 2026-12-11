<!-- Imagen con sustituta (T-FE-025): si falta o falla, nunca un icono roto. -->
<template>
  <img v-if="src && !fallo" :src="src" :alt="alt" loading="lazy" @error="fallo = true" />
  <div v-else class="imagen-sustituta" data-testid="imagen-sustituta" role="img" aria-label="Imagen no disponible">
    <svg viewBox="0 0 24 24" width="40" height="40" aria-hidden="true">
      <circle cx="10" cy="10" r="6.5" fill="none" stroke="currentColor" stroke-width="1.5" />
      <line x1="14.8" y1="14.8" x2="20.5" y2="20.5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" />
    </svg>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
const props = defineProps({ src: String, alt: { type: String, default: '' } })
const fallo = ref(false)
watch(() => props.src, () => { fallo.value = false })
</script>
