<!-- Tarjeta de producto (RF-03, RF-04; Editorial Bento §4): imagen con favorito → marca/modelo → título
     → precio protagonista → pastilla de tiendas comparadas → fecha de consulta. -->
<template>
  <article class="tarjeta" data-testid="tarjeta">
    <RouterLink :to="`/producto/${producto.id}`" class="tarjeta-enlace">
      <div class="tarjeta-imagen"><ImagenProducto :src="producto.image" :alt="producto.name" :categoria-slug="producto.category?.slug || categoriaSlug" /></div>
      <div class="tarjeta-cuerpo">
        <p v-if="marcaModelo" class="t-meta tarjeta-marca" data-testid="marca-modelo">{{ marcaModelo }}</p>
        <h3 class="t-h3 dos-lineas">{{ producto.name }}</h3>
        <div class="tarjeta-pie">
          <span v-if="precio" class="tarjeta-precio-etiqueta">Desde</span>
          <p v-if="precio" class="tarjeta-precio">
            <span class="t-precio">{{ precio }}</span>
            <PastillaAhorro v-if="producto.has_best_price" etiqueta="Mejor precio" />
          </p>
          <p v-else class="tarjeta-precio t-meta">Precio no disponible</p>
          <span v-if="producto.store_count > 0" class="pastilla-tiendas">{{ resumenTiendas }}</span>
          <p v-if="precio" class="t-meta t-fecha">{{ formatConsultado(producto.price_checked_at) }}</p>
          <span class="tarjeta-accion">Ver precios <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M5 12h14m-6-6 6 6-6 6" /></svg></span>
        </div>
      </div>
    </RouterLink>
    <BotonFavorito class="tarjeta-favorito" :id="producto.id" />
  </article>
</template>

<script setup>
import { computed } from 'vue'
import BotonFavorito from './BotonFavorito.vue'
import ImagenProducto from './ImagenProducto.vue'
import PastillaAhorro from './PastillaAhorro.vue'
import { formatPrecio, formatConsultado, contarTiendas } from '@/services/formato'

const props = defineProps({ producto: { type: Object, required: true }, categoriaSlug: { type: String, default: '' } })
const marcaModelo = computed(() => [props.producto.brand, props.producto.model].filter((x) => x && String(x).trim()).join(', '))
const precio = computed(() => formatPrecio(props.producto.min_price, props.producto.currency))
const tiendas = computed(() => contarTiendas(props.producto.store_count))
const resumenTiendas = computed(() =>
  props.producto.store_count === 1 ? `Precio en ${tiendas.value}` : `Comparado en ${tiendas.value}`)
</script>
