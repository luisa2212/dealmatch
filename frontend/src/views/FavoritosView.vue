<!-- Favoritos (RF-12, UI §5, DESIGN.md §8.6): datos actuales desde la API; inactivos no rompen la vista. -->
<template>
  <div class="favoritos">
    <h1 class="t-h1">Favoritos ({{ favoritos.total }})</h1>
    <p class="t-meta">Se guardan en este navegador.</p>
    <p v-if="favoritos.aviso" class="nota" role="status">{{ favoritos.aviso }}</p>
    <div v-if="!favoritos.total" class="estado-vacio">
      <Mascota estado="confundido" class="mascota-vacio" />
      <p>Aún no tienes favoritos. Guarda productos con el corazón para verlos aquí.</p>
      <RouterLink to="/#categorias" class="btn btn-secundario">Explorar categorías</RouterLink>
    </div>
    <div v-else-if="cargando" aria-busy="true" class="rejilla"><span class="solo-lectores">Cargando</span><div v-for="n in favoritos.total" :key="n" class="esqueleto" /></div>
    <div v-else class="rejilla">
      <template v-for="it in items" :key="it.id">
        <TarjetaProducto v-if="it.producto" :producto="it.producto" />
        <article v-else-if="it.estado === 'no_disponible'" class="tarjeta no-disponible" data-testid="favorito-no-disponible">
          <p class="t-h3">Este producto ya no está disponible</p>
          <p class="t-meta">Ya no lo estamos siguiendo.</p>
          <button type="button" class="btn btn-secundario" @click="favoritos.quitar(it.id)">Quitar de favoritos</button>
        </article>
        <article v-else class="tarjeta no-disponible" role="alert">
          <p class="t-meta">No pudimos cargar este producto.</p>
          <button type="button" class="btn btn-secundario" @click="cargar">Reintentar</button>
        </article>
      </template>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import TarjetaProducto from '@/components/TarjetaProducto.vue'
import Mascota from '@/components/Mascota.vue'
import { useFavoritos } from '@/stores/favoritos'
import { api } from '@/services/api'

const favoritos = useFavoritos()
const items = ref([])
const cargando = ref(false)

// Convierte el detalle actual en la forma de tarjeta, con el Mejor precio decidido por el backend.
function aTarjeta(d) {
  const ofertas = d.comparison?.offers ?? []
  const mejor = ofertas.find((o) => o.is_best_price)
  const conPrecio = ofertas.filter((o) => o.price != null && o.comparable !== false)
  const minima = mejor ?? conPrecio.sort((a, b) => Number(a.comparable_total ?? a.price) - Number(b.comparable_total ?? b.price))[0]
  return {
    id: d.id, name: d.name, brand: d.brand, model: d.model, image: d.images?.[0] ?? null,
    min_price: minima?.price ?? null, currency: minima?.currency ?? d.comparison?.currency, price_checked_at: minima?.checked_at ?? null,
    has_best_price: !!mejor, store_count: new Set(ofertas.map((o) => o.store.id)).size,
  }
}

async function cargar() {
  cargando.value = true
  items.value = await Promise.all(favoritos.ids.map(async (id) => {
    try { return { id, producto: aTarjeta(await api.producto(id)) } } catch (e) {
      return { id, estado: ['inactivo', 'no_encontrado'].includes(e.tipo) ? 'no_disponible' : 'error' }
    }
  }))
  cargando.value = false
}
// Al quitar uno se filtra sin recargar; si aparece uno nuevo, se recarga desde la API.
watch(() => favoritos.ids.join(','), () => {
  const cargados = new Set(items.value.map((i) => i.id))
  if (items.value.length && favoritos.ids.every((id) => cargados.has(id))) {
    items.value = items.value.filter((i) => favoritos.ids.includes(i.id))
  } else cargar()
}, { immediate: true })
</script>
