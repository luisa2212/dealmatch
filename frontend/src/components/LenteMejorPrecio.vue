<!-- La lente (DESIGN.md §6): aro de latón con mango; único elemento audaz. Solo cuando el backend marca el Mejor precio. -->
<template>
  <svg class="lente" :class="{ dibujar }" viewBox="0 0 24 24" :width="tamano" :height="tamano"
       role="img" :aria-label="etiqueta" focusable="false">
    <circle class="aro" cx="10" cy="10" r="6.5" fill="none" stroke-width="2" />
    <line x1="14.8" y1="14.8" x2="20.5" y2="20.5" stroke-width="2.4" stroke-linecap="round" />
  </svg>
</template>

<script setup>
defineProps({
  etiqueta: { type: String, default: 'Mejor precio' },
  tamano: { type: [Number, String], default: 20 },
  dibujar: { type: Boolean, default: false },
})
</script>
