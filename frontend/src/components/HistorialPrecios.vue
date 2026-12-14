<!-- Cada punto es una consulta real; las tiendas y los huecos permanecen separados. -->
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
          <p class="historial-explicacion">Cada fila es una tienda y cada columna una fecha de consulta. Los precios se leen en cada punto; no hay líneas ni continuidad supuesta entre consultas.</p>
          <ul class="leyenda" aria-label="Cómo leer la gráfica">
            <li><span class="historial-punto" aria-hidden="true" />Precio registrado</li>
            <li><span aria-hidden="true">—</span>Sin consulta en esa fecha</li>
          </ul>
          <div class="historial-grafico" tabindex="0" role="region" aria-label="Puntos por tienda y fecha; desplázate horizontalmente para ver todas las consultas">
            <table class="historial-matriz" data-testid="grafico-historial">
              <caption class="solo-lectores">Precios por tienda y fecha, en orden cronológico. Cada punto representa un registro independiente.</caption>
              <thead>
                <tr><th scope="col">Tienda</th><th v-for="fecha in fechas" :key="fecha" scope="col">{{ formatConsultado(new Date(fecha).toISOString()) }}</th></tr>
              </thead>
              <tbody>
                <tr v-for="(s, i) in visibles" :key="i">
                  <th scope="row">{{ s.tienda }}</th>
                  <td v-for="fecha in fechas" :key="fecha">
                    <template v-if="s.puntos.some((p) => p.t === fecha)">
                      <span v-for="(p, j) in s.puntos.filter((p) => p.t === fecha)" :key="j" class="historial-captura">
                        <span class="historial-punto" aria-hidden="true" />
                        <strong>{{ formatPrecio(p.r.price, p.r.currency) }}</strong>
                      </span>
                    </template>
                    <span v-else class="historial-hueco"><span aria-hidden="true">—</span><span class="solo-lectores">Sin consulta en esta fecha</span></span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
          <p class="historial-explicacion">Las columnas muestran las fechas disponibles, no intervalos regulares. Un mismo precio en dos tiendas corresponde a dos consultas independientes.</p>
        </template>
      </div>
      <div id="historial-tabla" v-show="vista === 'tabla'" class="registros">
        <table data-testid="tabla-historial">
          <caption class="solo-lectores">Todos los registros de precio por fecha y tienda</caption>
          <thead><tr><th scope="col">Fecha de consulta</th><th scope="col">Tienda</th><th scope="col" class="n">Precio</th></tr></thead>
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
import { computed, ref, watch } from 'vue'
import { series } from '@/services/historial'
import { formatPrecio, formatConsultado } from '@/services/formato'

const props = defineProps({ registros: { type: Array, default: () => [] }, abierto: Boolean })
const vista = ref(props.abierto ? 'tabla' : 'grafica')
const seleccion = ref('todas')
watch(() => props.registros, () => { seleccion.value = 'todas' })
const todas = computed(() => series(props.registros))
const visibles = computed(() => seleccion.value === 'todas' ? todas.value : todas.value.filter((_, i) => String(i) === seleccion.value))
const fechas = computed(() => [...new Set(visibles.value.flatMap((s) => s.puntos.map((p) => p.t)))].sort((a, b) => a - b))
const ordenados = computed(() => [...props.registros].sort((a, b) => new Date(a.checked_at) - new Date(b.checked_at)))
</script>
