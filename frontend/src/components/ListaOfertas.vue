<!-- Comparativa de ofertas (RF-07, RF-08, RF-09, RN-5…RN-8; DESIGN.md §8.4). El Mejor precio lo decide el backend. -->
<template>
  <section class="ofertas" aria-labelledby="ofertas-titulo">
    <h2 id="ofertas-titulo" class="t-h2">Precios en tiendas</h2>
    <p class="t-meta">{{ subtitulo }}</p>
    <ol class="lista-ofertas" tabindex="0" aria-label="Ofertas por tienda; lista desplazable en escritorio">
      <li v-for="o in comparacion.offers" :key="o.id" class="oferta" :class="{ mejor: o.is_best_price }" data-testid="oferta">
        <p v-if="o.is_best_price" class="oferta-mejor"><PastillaAhorro /></p>
        <div class="oferta-fila">
          <span class="oferta-tienda">
            <img v-if="o.store.logo_url" :src="o.store.logo_url" alt="" width="24" height="24" />{{ o.store.name }}
          </span>
          <span class="libreta-guia" aria-hidden="true" />
          <span class="t-precio">{{ formatPrecio(o.price, o.currency) ?? 'Precio no disponible' }}</span>
        </div>
        <p v-if="diferencia(o)" class="oferta-diferencia">{{ diferencia(o) }}</p>
        <p v-if="o.shipping_cost !== null && o.shipping_cost !== undefined" class="t-meta">
          {{ Number(o.shipping_cost) === 0 ? 'Envío gratis según la tienda' : `Envío ${formatPrecio(o.shipping_cost, o.currency)}` }}
        </p>
        <p v-if="o.comparable === false" class="t-meta">En otra moneda: no compite por el Mejor precio.</p>
        <p class="t-meta">{{ textoDisponibilidad(o.availability) }}</p>
        <p class="t-meta oferta-fecha">{{ formatConsultado(o.checked_at) }}</p>
        <a :href="o.url" target="_blank" rel="noopener noreferrer" class="btn" :class="o.is_best_price ? 'btn-primario' : 'btn-secundario'">
          {{ o.source === 'dataset' ? 'Ver fuente de datos' : `Ir a ${o.store.name}` }}
          <span class="solo-lectores">(se abre en otra pestaña)</span>
        </a>
      </li>
    </ol>
    <p v-if="comparacion.charges_may_not_be_included" class="nota">
      El precio publicado puede no incluir envío ni impuestos, salvo que se indique.
    </p>
    <p v-if="hayDataset" class="nota">
      Algunos precios provienen de datos públicos de ACODECO tomados en locales físicos; el enlace lleva a la fuente oficial.
    </p>
  </section>
</template>

<script setup>
import { computed } from 'vue'
import PastillaAhorro from './PastillaAhorro.vue'
import { formatPrecio, formatConsultado, textoDisponibilidad, contarTiendas } from '@/services/formato'

const props = defineProps({ comparacion: { type: Object, required: true } })
const subtitulo = computed(() => `${contarTiendas(props.comparacion.offers.length)}, ordenadas por precio`)
// La interfaz no elige el Mejor precio: solo resta contra la oferta que marcó el backend (T-FE-064).
const mejor = computed(() => props.comparacion.offers.find((o) => o.is_best_price) ?? null)
const total = (o) => Number(o.comparable_total ?? o.price)
function diferencia(o) {
  const m = mejor.value
  if (!m || o.is_best_price || o.comparable === false || m.currency !== o.currency) return null
  const d = total(o) - total(m)
  if (!Number.isFinite(d) || d <= 0) return null
  return `${formatPrecio(d.toFixed(2), o.currency)} por encima de la oferta más baja`
}
const hayDataset = computed(() => props.comparacion.offers.some((o) => o.source === 'dataset'))
</script>
