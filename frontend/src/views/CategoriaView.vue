<!-- Exploración por categoría (FLUJO-2, UI §3). -->
<template>
  <nav class="migas t-meta" aria-label="Ruta de navegación">
    <ol>
      <li><RouterLink to="/">Inicio</RouterLink></li>
      <li><RouterLink to="/#categorias">Categorías</RouterLink></li>
      <li><span aria-current="page">{{ nombre }}</span></li>
    </ol>
  </nav>
  <label v-if="cats.datos.value?.results.length" class="selector-categoria">
    <span>Categoría</span>
    <select :value="String(route.params.id)" @change="router.push({ path: `/categoria/${$event.target.value}`, query: { orden: route.query.orden } })">
      <option v-for="categoria in cats.datos.value.results" :key="categoria.id" :value="String(categoria.id)">{{ categoria.name }}</option>
    </select>
  </label>
  <ListadoProductos :datos="c.datos.value" :cargando="c.cargando.value" :error="c.error.value" :orden="route.query.orden ?? ''"
                    @ordenar="(o) => navegar({ orden: o || undefined, pagina: undefined })" @pagina="(p) => navegar({ pagina: String(p) })" @reintentar="cargar">
    <template #titulo>{{ nombre }}</template>
    <template #vacio>
      <p>Esta categoría todavía no tiene productos.</p>
      <RouterLink to="/#categorias" class="btn btn-secundario">Ver otras categorías</RouterLink>
    </template>
  </ListadoProductos>
</template>

<script setup>
import { computed, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import ListadoProductos from '@/components/ListadoProductos.vue'
import { api } from '@/services/api'
import { usarCarga } from '@/services/usarCarga'

const route = useRoute()
const router = useRouter()
const c = usarCarga((p) => api.productosDeCategoria(route.params.id, p))
const cats = usarCarga(api.categorias)
const nombre = computed(() => cats.datos.value?.results.find((x) => String(x.id) === String(route.params.id))?.name ?? 'Categoría')
const cargar = () => c.cargar({ page: route.query.pagina, ordering: route.query.orden })
const navegar = (cambio) => router.push({ path: route.path, query: { ...route.query, ...cambio } })
onMounted(() => cats.cargar())
watch(() => route.fullPath, cargar, { immediate: true })
</script>
