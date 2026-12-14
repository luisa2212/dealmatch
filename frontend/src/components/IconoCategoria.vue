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
  supermercado: 'M3 9h18l-2 11H5L3 9z M8 9l3-6 M16 9l-3-6 M9 13v3 M15 13v3',
  medicamentos: 'M8 3h8v4H8z M9 7v2H7v12h10V9h-2V7 M10 15h4 M12 13v4',
  maquillaje: 'M8.5 21h7v-8.5h-7z M10 12.5V7.5l4-3.5v8.5',
  hogar: 'M3.5 11L12 4l8.5 7 M5.5 9.5V20h13V9.5 M10 20v-5.5h4V20',
}
const props = defineProps({ slug: { type: String, default: '' } })
const trazo = computed(() => TRAZOS[props.slug] ?? 'M3 3h18v18H3z M3 17l6-6 4 4 3-5 5 8 M7 7h.01')
</script>
