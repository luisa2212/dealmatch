<!-- Historial por tienda: capturas reales, sin unir tiendas ni rellenar huecos. -->
<template>
  <section class="historial" aria-labelledby="historial">
    <h2 id="historial" class="t-h2">Historial de precios</h2>
    <p v-if="!registros.length" class="t-meta">Aún no hay registros de precio para este producto.</p>
    <template v-else>
      <p class="t-meta">{{ registros.length }} {{ registros.length === 1 ? 'registro' : 'registros' }} · {{ todas.length }} {{ todas.length === 1 ? 'tienda' : 'tiendas' }}</p>
      <p class="historial-explicacion">Cada precio corresponde a una consulta en una tienda, no a un seguimiento continuo.</p>
      <ul class="historial-resumen" aria-label="Último precio registrado por tienda">
        <li v-for="(s, i) in todas" :key="i">
          <h3 class="t-h3">{{ s.tienda }}</h3>
          <p class="t-meta">{{ s.puntos.length === 1 ? 'Único registro' : 'Último registro' }}</p>
          <p class="t-precio">{{ formatPrecio(ultimo(s).r.price, ultimo(s).r.currency) }}</p>
          <p class="t-meta">{{ formatConsultado(ultimo(s).r.checked_at) }}</p>
          <p v-if="s.puntos.length > 1" class="t-meta">{{ s.puntos.length }} registros en esta tienda</p>
        </li>
      </ul>
      <p v-if="soloUnoPorTienda" class="nota">Solo hay una consulta por tienda. Aunque los precios coincidan, son registros independientes y no muestran una evolución.</p>
      <template v-else-if="todas.length">
        <label class="historial-selector">
          <span>Ver evolución de</span>
          <select v-model.number="seleccion">
            <option v-for="(s, i) in todas" :key="i" :value="i">{{ s.tienda }}</option>
          </select>
        </label>
        <div class="historial-serie" aria-live="polite">
          <h3 class="t-h3">{{ actual.tienda }}</h3>
          <p v-if="puntos.length < 2" class="t-meta">Esta tienda tiene un único registro. Su precio y fecha aparecen en el resumen.</p>
          <p v-else-if="monedasDistintas" class="t-meta">Hay registros en distintas monedas. Consulta sus importes en la tabla; no se comparan en una misma escala.</p>
          <template v-else>
            <p class="t-meta">{{ descripcion }}</p>
            <ul class="leyenda" aria-label="Cómo leer el gráfico">
              <li><span class="historial-punto" aria-hidden="true" />Precio consultado</li>
              <li><span class="historial-trazo" aria-hidden="true" />Une consultas de esta tienda; los huecos se conservan</li>
            </ul>
            <div class="historial-grafico" tabindex="0" role="region" :aria-label="`Gráfico de ${actual.tienda}; desplazable horizontalmente`">
              <svg class="grafico" data-testid="grafico-historial" :viewBox="`0 0 ${W} ${H}`" role="img" :aria-label="`${actual.tienda}. ${descripcion}`" :data-margen-izq="MI">
                <line :x1="MI" :x2="W - M" :y1="y(pMax)" :y2="y(pMax)" class="rejilla-linea" />
                <line :x1="MI" :x2="W - M" :y1="H - M" :y2="H - M" class="eje" />
                <text :x="MI" :y="H - 10" class="eje-texto">{{ fechaMin }}</text>
                <text v-if="tMax !== tMin" :x="W - M" :y="H - 10" class="eje-texto" text-anchor="end">{{ fechaMax }}</text>
                <text :x="MI - 10" :y="y(pMax) + 4" class="eje-texto" text-anchor="end">{{ precioMax }}</text>
                <text v-if="pMax !== pMin" :x="MI - 10" :y="y(pMin) + 4" class="eje-texto" text-anchor="end">{{ precioMin }}</text>
                <path v-for="(tr, j) in actual.tramos" :key="j" data-serie :d="escalon(tr)" fill="none" stroke="var(--color-primary)" stroke-width="2" />
                <circle v-for="(p, k) in puntos" :key="k" data-punto :cx="x(p.t)" :cy="y(p.precio)" r="5" fill="var(--color-primary)" stroke="var(--color-surface)" stroke-width="1.5">
                  <title>{{ actual.tienda }}, {{ formatPrecio(p.r.price, p.r.currency) }}, {{ formatConsultado(p.r.checked_at) }}</title>
                </circle>
              </svg>
            </div>
          </template>
        </div>
      </template>
      <details class="registros" :open="abierto || soloUnoPorTienda">
        <summary>Ver todos los registros ({{ registros.length }})</summary>
        <table data-testid="tabla-historial">
          <caption class="solo-lectores">Registros de precio por fecha y tienda</caption>
          <thead><tr><th scope="col">Fecha de consulta</th><th scope="col">Tienda</th><th scope="col" class="n">Precio</th></tr></thead>
          <tbody>
            <tr v-for="(r, i) in ordenados" :key="i">
              <td>{{ formatConsultado(r.checked_at) }}</td><td>{{ r.store?.name }}</td>
              <td class="n">{{ formatPrecio(r.price, r.currency) }}</td>
            </tr>
          </tbody>
        </table>
      </details>
    </template>
  </section>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import { series } from '@/services/historial'
import { formatPrecio, formatConsultado, formatFechaCorta } from '@/services/formato'

const props = defineProps({ registros: { type: Array, default: () => [] }, abierto: Boolean })
const W = 720, H = 260, M = 32, MI = 120
const seleccion = ref(0)
watch(() => props.registros, () => { seleccion.value = 0 })
const todas = computed(() => series(props.registros))
const actual = computed(() => todas.value[seleccion.value] ?? todas.value[0])
const ultimo = (s) => s.puntos[s.puntos.length - 1]
const ordenados = computed(() => [...props.registros].sort((a, b) => new Date(a.checked_at) - new Date(b.checked_at)))
const puntos = computed(() => actual.value?.puntos ?? [])
const monedasDistintas = computed(() => new Set(puntos.value.map((p) => p.r.currency)).size > 1)
const tMin = computed(() => Math.min(...puntos.value.map((p) => p.t)))
const tMax = computed(() => Math.max(...puntos.value.map((p) => p.t)))
const pMin = computed(() => Math.min(...puntos.value.map((p) => p.precio)))
const pMax = computed(() => Math.max(...puntos.value.map((p) => p.precio)))
const x = (t) => (tMax.value === tMin.value ? (MI + W - M) / 2 : MI + 12 + ((t - tMin.value) / (tMax.value - tMin.value)) * (W - MI - M - 24))
const y = (p) => (pMax.value === pMin.value ? H / 2 : H - M - ((p - pMin.value) / (pMax.value - pMin.value)) * (H - 2 * M))
const escalon = (tr) => tr.reduce((d, p, i) => (i === 0 ? `M${x(p.t)},${y(p.precio)}` : `${d} H${x(p.t)} V${y(p.precio)}`), '')
const moneda = computed(() => puntos.value[0]?.r.currency ?? 'USD')
const fechaMin = computed(() => formatFechaCorta(new Date(tMin.value).toISOString()))
const fechaMax = computed(() => formatFechaCorta(new Date(tMax.value).toISOString()))
const precioMin = computed(() => formatPrecio(pMin.value, moneda.value))
const precioMax = computed(() => formatPrecio(pMax.value, moneda.value))
const soloUnoPorTienda = computed(() => todas.value.length > 0 && todas.value.every((s) => s.puntos.length === 1))
const descripcion = computed(() => {
  const periodo = tMin.value === tMax.value ? `el ${fechaMin.value}` : `del ${fechaMin.value} al ${fechaMax.value}`
  const precios = pMin.value === pMax.value ? `Mismo precio en estas consultas: ${precioMin.value}.` : `Precios registrados entre ${precioMin.value} y ${precioMax.value}.`
  return `${puntos.value.length} consultas ${periodo}. ${precios}`
})
</script>
