<template>
  <nav v-if="paginas > 1" class="paginacion" aria-label="Paginación">
    <button type="button" class="btn btn-secundario" :disabled="pagina <= 1" data-testid="pagina-anterior" @click="$emit('ir', pagina - 1)">Anterior</button>
    <span class="t-meta">Página {{ pagina }} de {{ paginas }}</span>
    <button type="button" class="btn btn-secundario" :disabled="pagina >= paginas" data-testid="pagina-siguiente" @click="$emit('ir', pagina + 1)">Siguiente</button>
  </nav>
</template>
<script setup>
defineProps({ pagina: { type: Number, default: 1 }, paginas: { type: Number, default: 1 } })
defineEmits(['ir'])
</script>
