<!-- Tarjeta de producto (RF-03, RF-04, UI §3, DESIGN.md §8.2). -->
<template>
  <article class="tarjeta" data-testid="tarjeta">
    <RouterLink :to="`/producto/${producto.id}`" class="tarjeta-enlace">
      <div class="tarjeta-imagen"><ImagenProducto :src="producto.image" :alt="producto.name" /></div>
      <div class="tarjeta-cuerpo">
        <h3 class="t-h3 dos-lineas">{{ producto.name }}</h3>
        <p v-if="marcaModelo" class="t-meta" data-testid="marca-modelo">{{ marcaModelo }}</p>
        <div class="tarjeta-pie">
          <p v-if="precio" class="tarjeta-precio">
            <LenteMejorPrecio v-if="producto.has_best_price" :etiqueta="`Mejor precio entre ${tiendas}`" />
            <span class="t-precio">{{ precio }}</span>
          </p>
          <p v-else class="tarjeta-precio t-meta">Precio no disponible</p>
          <p v-if="producto.store_count > 0" class="t-meta">{{ resumenTiendas }}</p>
          <p v-if="precio" class="t-meta t-fecha">{{ formatConsultado(producto.price_checked_at) }}</p>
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
import LenteMejorPrecio from './LenteMejorPrecio.vue'
import { formatPrecio, formatConsultado, contarTiendas } from '@/services/formato'

const props = defineProps({ producto: { type: Object, required: true } })
const marcaModelo = computed(() => [props.producto.brand, props.producto.model].filter((x) => x && String(x).trim()).join(', '))
const precio = computed(() => formatPrecio(props.producto.min_price, props.producto.currency))
const tiendas = computed(() => contarTiendas(props.producto.store_count))
const resumenTiendas = computed(() =>
  props.producto.store_count === 1 ? `Precio en ${tiendas.value}` : `Precio más bajo en ${tiendas.value}`)
</script>
