<!-- Ícono lineal por categoría (Editorial Bento §4, bloques bento). Decorativo. -->
<template>
  <svg class="bento-icono" viewBox="0 0 24 24" width="28" height="28" aria-hidden="true" focusable="false"
       fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">
    <path :d="trazo" />
  </svg>
</template>

<script setup>
import { computed } from 'vue'
const TRAZOS = {
  electronicos: 'M3 5h18v11H3z M8 20h8 M12 16v4',
  supermercado: 'M3 4h2.2l2.3 10.5h10.8l2.2-7.5H6.4 M9.5 19.5h.01 M17 19.5h.01',
  medicamentos: 'M10.6 4.4a4.9 4.9 0 0 1 6.9 6.9l-6.2 6.2a4.9 4.9 0 0 1-6.9-6.9z M7.5 10.6l5.9 5.9',
  maquillaje: 'M8.5 21h7v-8.5h-7z M10 12.5V7.5l4-3.5v8.5',
  hogar: 'M3.5 11L12 4l8.5 7 M5.5 9.5V20h13V9.5 M10 20v-5.5h4V20',
}
const props = defineProps({ slug: { type: String, default: '' } })
const trazo = computed(() => TRAZOS[props.slug] ?? 'M4 6h16v12H4z')
</script>
