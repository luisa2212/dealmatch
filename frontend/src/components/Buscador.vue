<template>
  <form role="search" class="buscador" :class="{ compacto }" @submit.prevent="enviar">
    <svg class="buscador-icono" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false">
      <circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2" />
      <path d="M15.5 15.5L20 20" stroke="currentColor" stroke-width="2" stroke-linecap="round" />
    </svg>
    <input v-model="texto" type="search" name="q" aria-label="Busca un producto, una marca o un modelo"
           placeholder="Busca un producto, una marca o un modelo" autocomplete="off"
           @focus="$emit('enfoque', true)" @blur="$emit('enfoque', false)" />
    <button type="submit" class="btn btn-primario">Buscar</button>
  </form>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
defineProps({ compacto: Boolean })
defineEmits(['enfoque'])
const route = useRoute()
const router = useRouter()
const texto = ref(route.query.q ?? '')
watch(() => route.query.q, (q) => { texto.value = q ?? '' })
function enviar() {
  const q = texto.value.trim()
  if (q) router.push({ path: '/buscar', query: { q } })
}
</script>
