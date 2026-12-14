<!-- Resultados de búsqueda (FLUJO-1, UI §3). Consulta, orden y página viven en la URL. -->
<template>
  <nav class="migas t-meta" aria-label="Ruta de navegación">
    <ol>
      <li><RouterLink to="/">Inicio</RouterLink></li>
      <li><span aria-current="page">Búsqueda</span></li>
    </ol>
  </nav>
  <ListadoProductos :datos="c.datos.value" :cargando="c.cargando.value" :error="c.error.value" :orden="route.query.orden ?? ''"
                    @ordenar="(o) => navegar({ orden: o || undefined, pagina: undefined })" @pagina="(p) => navegar({ pagina: String(p) })" @reintentar="cargar">
    <template #titulo="{ total }">{{ c.datos.value ? `${contarResultados(total)} para "${q}"` : `Resultados para "${q}"` }}</template>
    <template #vacio>
      <p>No encontramos productos para "{{ q }}". Prueba con menos palabras o explora una categoría.</p>
      <RouterLink to="/#categorias" class="btn btn-secundario">Ver categorías</RouterLink>
    </template>
  </ListadoProductos>
</template>

<script setup>
import { computed, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import ListadoProductos from '@/components/ListadoProductos.vue'
import { api } from '@/services/api'
import { usarCarga } from '@/services/usarCarga'
import { contarResultados } from '@/services/formato'

const route = useRoute()
const router = useRouter()
const q = computed(() => String(route.query.q ?? '').trim())
const c = usarCarga(api.buscar)
const cargar = () => q.value && c.cargar({ q: q.value, page: route.query.pagina, ordering: route.query.orden })
const navegar = (cambio) => router.push({ path: '/buscar', query: { ...route.query, ...cambio } })
watch(() => route.fullPath, cargar, { immediate: true })
</script>
