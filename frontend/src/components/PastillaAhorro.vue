<!-- Pastilla de ahorro (Editorial Bento §2 y §4). Solo se usa cuando el backend marcó el Mejor precio:
     el precio más bajo nunca se comunica solo con color, siempre con este texto. -->
<template>
  <span class="pastilla-ahorro" :role="etiqueta ? 'img' : null" :aria-label="etiqueta || null">
    <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true" focusable="false">
      <path d="M3.5 8.5l3 3 6-7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />
    </svg>{{ texto }}
  </span>
</template>

<script setup>
defineProps({ texto: { type: String, default: 'Mejor precio' }, etiqueta: { type: String, default: '' } })
</script>
