<!-- Historial (RF-10, RF-11, UI §6): gráfico de escalones por tienda + tabla equivalente. -->
<template>
  <section class="historial" aria-labelledby="historial">
    <h2 id="historial" class="t-h2">Historial de precios</h2>
    <p v-if="!registros.length" class="t-meta">Aún no hay registros de precio para este producto.</p>
    <template v-else>
      <p class="t-meta">{{ descripcion }}</p>
      <ul class="leyenda" aria-label="Tiendas del historial">
        <li v-for="(s, i) in visibles" :key="s.tienda">
          <svg width="14" height="14" viewBox="-7 -7 14 14" aria-hidden="true"><path :d="forma(i)" :fill="color(i)" /></svg>
          {{ s.tienda }}
        </li>
        <li v-if="ocultas > 0" class="t-meta">y {{ ocultas }} más en la tabla</li>
      </ul>
      <svg class="grafico" data-testid="grafico-historial" :viewBox="`0 0 ${W} ${H}`" role="img" :aria-label="descripcion"
           :data-margen-izq="MI">
        <line :x1="MI" :x2="W - M" :y1="M" :y2="M" class="rejilla-linea" />
        <line :x1="MI" :x2="W - M" :y1="H - M" :y2="H - M" class="eje" />
        <text :x="MI" :y="H - 10" class="eje-texto">{{ fechaMin }}</text>
        <text :x="W - M" :y="H - 10" class="eje-texto" text-anchor="end">{{ fechaMax }}</text>
        <text :x="MI - 10" :y="M + 4" class="eje-texto eje-precio" text-anchor="end">{{ precioMax }}</text>
        <text v-if="pMax !== pMin" :x="MI - 10" :y="H - M + 4" class="eje-texto eje-precio" text-anchor="end">{{ precioMin }}</text>
        <g v-for="(s, i) in visibles" :key="s.tienda">
          <path v-for="(tr, j) in s.tramos" :key="j" data-serie :d="escalon(tr)" fill="none"
                :stroke="color(i)" stroke-width="2" :stroke-dasharray="i >= 4 ? '5 4' : null" />
          <path v-for="(p, k) in s.puntos" :key="'p' + k" data-punto :d="forma(i)" :fill="color(i)"
                :transform="`translate(${x(p.t)} ${y(p.precio)})`">
            <title>{{ s.tienda }}, {{ formatPrecio(p.r.price, p.r.currency) }}, {{ formatConsultado(p.r.checked_at).toLowerCase() }}</title>
          </path>
        </g>
      </svg>
      <p v-if="soloUnoPorTienda" class="t-meta">Cada tienda tiene un solo registro de precio; por eso no hay líneas.</p>
      <details class="registros" :open="abierto">
        <summary>Ver registros ({{ registros.length }})</summary>
        <table data-testid="tabla-historial">
          <caption class="solo-lectores">Registros de precio por fecha y tienda</caption>
          <thead><tr><th scope="col">Fecha</th><th scope="col">Tienda</th><th scope="col" class="n">Precio</th></tr></thead>
          <tbody>
            <tr v-for="(r, i) in ordenados" :key="i">
              <td>{{ formatFechaCorta(r.checked_at) }}</td><td>{{ r.store?.name }}</td>
              <td class="n">{{ formatPrecio(r.price, r.currency) }}</td>
            </tr>
          </tbody>
        </table>
      </details>
    </template>
  </section>
</template>

<script setup>
import { computed } from 'vue'
import { series } from '@/services/historial'
import { formatPrecio, formatConsultado, formatFechaCorta } from '@/services/formato'

const props = defineProps({ registros: { type: Array, default: () => [] }, abierto: Boolean })
const W = 720, H = 260, M = 32, MI = 80 // MI: margen izquierdo para las etiquetas de precio
const MAX_SERIES = 8 // propuesta: más series no se distinguen; todas siguen en la tabla
const COLORES = ['#096B66', '#244B79', '#A94D29', '#63566E', '#182D36'] // Series distinguibles también por forma y trazo.
const FORMAS = [
  'M0,-5a5,5 0 1,0 0.01,0z', 'M-4.5,-4.5h9v9h-9z', 'M0,-6L5.5,4.5h-11z', 'M0,-6L6,0L0,6L-6,0z',
  'M-5,-1.5h3.5v-3.5h3v3.5h3.5v3h-3.5v3.5h-3v-3.5h-3.5z',
]
const color = (i) => COLORES[Math.min(i, 4)]
const forma = (i) => FORMAS[Math.min(i, 4)]

const todas = computed(() => series(props.registros))
const visibles = computed(() => todas.value.slice(0, MAX_SERIES))
const ocultas = computed(() => todas.value.length - visibles.value.length)
const ordenados = computed(() => [...props.registros].sort((a, b) => new Date(a.checked_at) - new Date(b.checked_at)))
const puntos = computed(() => visibles.value.flatMap((s) => s.puntos))
const tMin = computed(() => Math.min(...puntos.value.map((p) => p.t)))
const tMax = computed(() => Math.max(...puntos.value.map((p) => p.t)))
const pMin = computed(() => Math.min(...puntos.value.map((p) => p.precio)))
const pMax = computed(() => Math.max(...puntos.value.map((p) => p.precio)))
const x = (t) => (tMax.value === tMin.value ? (MI + W - M) / 2 : MI + 12 + ((t - tMin.value) / (tMax.value - tMin.value)) * (W - MI - M - 24))
const y = (p) => (pMax.value === pMin.value ? M : H - M - ((p - pMin.value) / (pMax.value - pMin.value)) * (H - 2 * M))
const escalon = (tr) => tr.reduce((d, p, i) => (i === 0 ? `M${x(p.t)},${y(p.precio)}` : `${d} H${x(p.t)} V${y(p.precio)}`), '')
const moneda = computed(() => props.registros[0]?.currency ?? 'USD')
const fechaMin = computed(() => formatFechaCorta(new Date(tMin.value).toISOString()))
const fechaMax = computed(() => formatFechaCorta(new Date(tMax.value).toISOString()))
const precioMin = computed(() => formatPrecio(pMin.value, moneda.value))
const precioMax = computed(() => formatPrecio(pMax.value, moneda.value))
const soloUnoPorTienda = computed(() => todas.value.every((s) => s.puntos.length === 1))
const descripcion = computed(() => {
  const n = props.registros.length
  const t = todas.value.length
  return `${n} ${n === 1 ? 'registro' : 'registros'} de ${t} ${t === 1 ? 'tienda' : 'tiendas'}, entre ${fechaMin.value} y ${fechaMax.value}. Precio entre ${precioMin.value} y ${precioMax.value}.`
})
</script>
