<!-- Series por tienda: coordenadas reales y segmentos mensuales identificados. -->
<template>
  <section class="historial" aria-labelledby="historial">
    <h2 id="historial" class="t-h2">Historial de precios</h2>
    <p v-if="!registros.length" class="t-meta">Aún no hay registros de precio para este producto.</p>
    <template v-else>
      <p class="t-meta">{{ registros.length }} {{ registros.length === 1 ? 'registro' : 'registros' }} · {{ todas.length }} {{ todas.length === 1 ? 'tienda' : 'tiendas' }}</p>
      <div class="historial-vistas" role="group" aria-label="Vista del historial">
        <button type="button" :aria-pressed="vista === 'tabla'" aria-controls="historial-tabla" @click="vista = 'tabla'">Tabla</button>
        <button type="button" :aria-pressed="vista === 'grafica'" aria-controls="historial-grafica" @click="vista = 'grafica'">Gráfica</button>
      </div>
      <div id="historial-grafica" v-show="vista === 'grafica'">
        <p v-if="!todas.length" class="t-meta">No hay registros con precio y fecha para representar. Consulta la tabla.</p>
        <template v-else>
          <label class="historial-selector">
            <span>Mostrar</span>
            <select v-model="seleccion">
              <option value="todas">Todas las tiendas</option>
              <option v-for="(s, i) in todas" :key="i" :value="String(i)">{{ s.tienda }}</option>
            </select>
          </label>
          <p id="historial-descripcion" class="historial-explicacion" aria-live="polite">{{ descripcion }}</p>
          <p class="historial-explicacion">Los precios son los registrados; las líneas punteadas indican meses sin consulta.</p>
          <p v-if="hayOtrasMonedas" class="t-meta">La gráfica muestra USD. Los registros en otras monedas están en la tabla.</p>
          <div class="historial-leyenda" role="group" aria-label="Mostrar u ocultar tiendas en la gráfica">
            <button v-for="s in graficas" :key="s.indice" type="button" :aria-pressed="!ocultas.includes(s.indice)"
                    @click="alternar(s.indice)" @mouseenter="resaltar(s.indice)" @mouseleave="resaltar(null)" @focus="resaltar(s.indice)" @blur="resaltar(null)">
              <span class="historial-muestra" :style="{ backgroundColor: color(s.indice) }" aria-hidden="true" />
              {{ s.tienda }}<span v-if="ocultas.includes(s.indice)" class="t-meta">(oculta)</span>
            </button>
          </div>
          <div v-if="activas.length" class="historial-lienzo">
            <canvas v-if="vista === 'grafica'" ref="lienzo" data-testid="grafico-historial" role="img" aria-label="Historial por tienda, fechas reales y precios en USD" aria-describedby="historial-descripcion">{{ descripcion }} Consulta la vista Tabla para leer todos los registros.</canvas>
          </div>
          <p v-else class="nota">No hay tiendas visibles con registros en USD. Activa una tienda en la leyenda o consulta la tabla.</p>
          <p class="historial-explicacion">Toca un punto o acerca el cursor para consultar su tienda, fecha y precio. La leyenda permite ocultar tiendas; la tabla ofrece todos los datos con teclado.</p>
        </template>
      </div>
      <div id="historial-tabla" v-show="vista === 'tabla'" class="registros">
        <label class="historial-selector historial-orden">
          <span>Ordenar registros</span>
          <select v-model="ordenTabla">
            <option value="fecha">Fecha de consulta (orden original)</option>
            <option value="precio-desc">Precio: mayor a menor</option>
          </select>
        </label>
        <table data-testid="tabla-historial">
          <caption class="solo-lectores">Todos los registros de precio por fecha y tienda</caption>
          <thead><tr><th scope="col" :aria-sort="ordenTabla === 'fecha' ? 'ascending' : undefined">Fecha de consulta</th><th scope="col">Tienda</th><th scope="col" class="n" :aria-sort="ordenTabla === 'precio-desc' ? 'descending' : undefined">Precio</th></tr></thead>
          <tbody>
            <tr v-for="(r, i) in ordenados" :key="i">
              <td>{{ formatConsultado(r.checked_at) }}</td><td>{{ r.store?.name }}</td>
              <td class="n">{{ formatPrecio(r.price, r.currency) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>
  </section>
</template>

<script setup>
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { Chart, LineController, LineElement, PointElement, LinearScale, Tooltip } from 'chart.js'
import { series } from '@/services/historial'
import { formatPrecio, formatConsultado, formatFechaCorta } from '@/services/formato'

Chart.register(LineController, LineElement, PointElement, LinearScale, Tooltip)

const props = defineProps({ registros: { type: Array, default: () => [] }, abierto: Boolean })
const vista = ref(props.abierto ? 'tabla' : 'grafica')
const seleccion = ref('todas')
const ordenTabla = ref('fecha')
const ocultas = ref([])
const lienzo = ref(null)
let grafico
watch(() => props.registros, () => { seleccion.value = 'todas'; ocultas.value = [] })
watch(seleccion, () => { ocultas.value = [] })
const todas = computed(() => series(props.registros))
const graficas = computed(() => todas.value.map((s, indice) => ({
  ...s, indice, puntos: s.puntos.filter((p) => p.r.currency === 'USD' && Number.isFinite(p.t) && Number.isFinite(p.precio)),
})).filter((s) => s.puntos.length && (seleccion.value === 'todas' || String(s.indice) === seleccion.value)))
const activas = computed(() => graficas.value.filter((s) => !ocultas.value.includes(s.indice)))
const hayOtrasMonedas = computed(() => props.registros.some((r) => r.currency && r.currency !== 'USD'))
function precioOrden(registro) {
  const precio = registro.price
  return precio !== null && precio !== undefined && precio !== '' && Number.isFinite(Number(precio))
    ? Number(precio) : Number.NEGATIVE_INFINITY
}
const ordenados = computed(() => {
  const registros = [...props.registros].sort((a, b) => new Date(a.checked_at) - new Date(b.checked_at))
  return ordenTabla.value === 'precio-desc'
    ? registros.sort((a, b) => (precioOrden(b) - precioOrden(a)) || 0)
    : registros
})
const COLORES = ['#096B66', '#244B79', '#A94D29', '#75468A', '#556322', '#9A3556', '#3F5F76', '#594B3D']
const FORMAS = ['circle', 'rect', 'triangle', 'rectRot', 'crossRot', 'star', 'cross', 'rectRounded']
const color = (i) => COLORES[i % COLORES.length]
const mes = new Intl.DateTimeFormat('en', { timeZone: 'America/Panama', year: 'numeric', month: 'numeric' })
function indiceMes(t) {
  const partes = Object.fromEntries(mes.formatToParts(new Date(t)).map((p) => [p.type, p.value]))
  return Number(partes.year) * 12 + Number(partes.month)
}
const hayMesSinConsulta = (ctx) => indiceMes(ctx.p1.parsed.x) - indiceMes(ctx.p0.parsed.x) > 1
const descripcion = computed(() => {
  const puntos = activas.value.flatMap((s) => s.puntos.map((p) => ({ ...p, tienda: s.tienda })))
  if (!puntos.length) return 'No hay consultas visibles en USD.'
  const minimo = Math.min(...puntos.map((p) => p.precio))
  const maximo = Math.max(...puntos.map((p) => p.precio))
  const tiendas = [...new Set(puntos.filter((p) => p.precio === minimo).map((p) => p.tienda))].join(', ')
  const desde = formatFechaCorta(new Date(Math.min(...puntos.map((p) => p.t))).toISOString())
  const hasta = formatFechaCorta(new Date(Math.max(...puntos.map((p) => p.t))).toISOString())
  return `${puntos.length} ${puntos.length === 1 ? 'consulta' : 'consultas'} del ${desde} al ${hasta}. Mínimo registrado: ${formatPrecio(minimo)} en ${tiendas}. Rango: ${formatPrecio(minimo)} a ${formatPrecio(maximo)}.`
})
function alternar(indice) {
  ocultas.value = ocultas.value.includes(indice) ? ocultas.value.filter((i) => i !== indice) : [...ocultas.value, indice]
}
function resaltar(indice) {
  if (!grafico) return
  grafico.data.datasets.forEach((d) => {
    const resaltada = d.tiendaIndice === indice
    d.borderWidth = resaltada ? 4 : 2
    d.pointRadius = resaltada ? 7 : 5
    d.order = resaltada ? -1 : 0
  })
  grafico.update('none')
}
function dibujar() {
  grafico?.destroy()
  grafico = null
  if (!lienzo.value || !activas.value.length || vista.value !== 'grafica') return
  const puntos = activas.value.flatMap((s) => s.puntos)
  const minimo = Math.min(...puntos.map((p) => p.precio)), maximo = Math.max(...puntos.map((p) => p.precio))
  const desde = Math.min(...puntos.map((p) => p.t)), hasta = Math.max(...puntos.map((p) => p.t))
  const margen = Math.max((maximo - minimo) * .12, Math.abs(maximo) * .02, .01)
  grafico = new Chart(lienzo.value, {
    type: 'line',
    data: { datasets: activas.value.map((s) => ({
      label: s.tienda, tiendaIndice: s.indice,
      data: s.puntos.map((p) => ({ x: p.t, y: p.precio, fecha: p.r.checked_at })),
      borderColor: color(s.indice), backgroundColor: color(s.indice), borderWidth: 2,
      pointStyle: FORMAS[s.indice % FORMAS.length], pointRadius: 5, pointHoverRadius: 8, pointHitRadius: 14,
      tension: 0, fill: false, spanGaps: false,
      segment: { borderDash: (ctx) => hayMesSinConsulta(ctx) ? [3, 6] : undefined,
        borderColor: (ctx) => hayMesSinConsulta(ctx) ? `${color(s.indice)}66` : color(s.indice) },
    })) },
    options: {
      responsive: true, maintainAspectRatio: false, animation: false, parsing: false,
      interaction: { mode: 'nearest', intersect: false },
      plugins: { tooltip: { callbacks: {
        title: (items) => items.length ? formatConsultado(items[0].raw.fecha) : '',
        label: (item) => `${item.dataset.label}: ${formatPrecio(item.parsed.y)}`,
      } } },
      scales: {
        x: { type: 'linear', min: desde === hasta ? desde - 43200000 : desde,
          max: desde === hasta ? hasta + 43200000 : hasta,
          title: { display: true, text: 'Fecha de consulta' },
          ticks: { maxTicksLimit: 5, maxRotation: 0, callback: (v) => formatFechaCorta(new Date(Number(v)).toISOString()) } },
        y: { type: 'linear', min: minimo >= 0 ? Math.max(0, minimo - margen) : minimo - margen, max: maximo + margen,
          title: { display: true, text: 'Precio (USD)' }, ticks: { callback: (v) => formatPrecio(v) } },
      },
    },
  })
}
watch([lienzo, activas, vista], dibujar, { flush: 'post' })
onBeforeUnmount(() => grafico?.destroy())
</script>
