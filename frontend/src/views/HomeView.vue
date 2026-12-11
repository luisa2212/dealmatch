<!-- Inicio (UI §2, DESIGN.md §8.1). -->
<template>
  <div class="inicio">
    <section class="hero">
      <div class="hero-texto">
        <h1 class="t-display">Compara precios de tiendas en Panamá</h1>
        <Buscador />
      </div>
      <Mascota class="hero-mascota" />
    </section>
    <div class="linea-tierra" aria-hidden="true" />

    <section id="categorias" aria-labelledby="cat-titulo" class="bloque">
      <h2 id="cat-titulo" class="t-h2">Explora por categoría</h2>
      <EstadoVista :cargando="cats.cargando.value" :error="cats.error.value" :esqueletos="0" @reintentar="cats.cargar()">
        <ul class="chips">
          <li v-for="c in cats.datos.value?.results ?? []" :key="c.id"><RouterLink :to="`/categoria/${c.id}`" class="chip">{{ c.name }}</RouterLink></li>
        </ul>
      </EstadoVista>
    </section>

    <section v-if="recientesConFecha.length" aria-labelledby="rec-titulo" class="bloque">
      <h2 id="rec-titulo" class="t-h2">Ofertas recientes</h2>
      <p class="t-meta">Los precios capturados más recientemente, con su fecha de consulta.</p>
      <ul class="rejilla recientes">
        <li v-for="o in recientesConFecha" :key="o.id" class="reciente">
          <RouterLink :to="`/producto/${o.product.id}`" class="reciente-enlace">
            <span class="t-h3 dos-lineas">{{ o.product.name }}</span>
            <span class="t-precio">{{ formatPrecio(o.price, o.currency) }}</span>
            <span class="t-meta">{{ o.store.name }}</span>
            <span class="t-meta">{{ formatConsultado(o.checked_at) }}</span>
          </RouterLink>
        </li>
      </ul>
    </section>
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import Buscador from '@/components/Buscador.vue'
import Mascota from '@/components/Mascota.vue'
import EstadoVista from '@/components/EstadoVista.vue'
import { api } from '@/services/api'
import { usarCarga } from '@/services/usarCarga'
import { formatPrecio, formatConsultado } from '@/services/formato'

const cats = usarCarga(api.categorias)
const rec = usarCarga(api.recientes)
const recientesConFecha = computed(() => (rec.datos.value?.results ?? []).filter((o) => o.checked_at && o.price != null && o.product))
onMounted(() => { cats.cargar(); rec.cargar() })
</script>
