<template>
  <form role="search" class="buscador" :class="{ compacto }" @submit.prevent="enviar">
    <input v-model="texto" type="search" name="q" aria-label="Busca un producto, una marca o un modelo"
           placeholder="Busca un producto, una marca o un modelo" autocomplete="off" />
    <button type="submit" class="btn btn-primario">Buscar</button>
  </form>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
defineProps({ compacto: Boolean })
const route = useRoute()
const router = useRouter()
const texto = ref(route.query.q ?? '')
watch(() => route.query.q, (q) => { texto.value = q ?? '' })
function enviar() {
  const q = texto.value.trim()
  if (q) router.push({ path: '/buscar', query: { q } })
}
</script>
