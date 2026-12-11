<!-- Inicio (UI §2, DESIGN.md §8.1 y §16). -->
<template>
  <div class="inicio">
    <section class="hero" aria-labelledby="hero-titulo">
      <div class="hero-texto">
        <h1 id="hero-titulo" class="t-display">¿Dónde está más barato?</h1>
        <p class="hero-bajada">Busca un producto y compara lo que cobran las tiendas de Panamá, con la fecha de cada precio.</p>
        <Buscador />
      </div>
      <div class="hero-madriguera" aria-hidden="true">
        <Mascota class="hero-mascota" />
      </div>
    </section>

    <section id="categorias" aria-labelledby="cat-titulo" class="bloque">
      <h2 id="cat-titulo" class="t-h2">Explora por categoría</h2>
      <EstadoVista :cargando="cats.cargando.value" :error="cats.error.value" :esqueletos="0" @reintentar="cats.cargar()">
        <nav aria-label="Categorías">
          <ul class="tuneles">
            <li v-for="c in cats.datos.value?.results ?? []" :key="c.id">
              <RouterLink :to="`/categoria/${c.id}`" class="tunel">{{ c.name }}</RouterLink>
            </li>
          </ul>
        </nav>
      </EstadoVista>
    </section>

    <section v-if="recientesConFecha.length" aria-labelledby="rec-titulo" class="bloque">
      <h2 id="rec-titulo" class="t-h2">Ofertas recientes</h2>
      <p class="t-meta">Los últimos precios que capturamos, cada uno con su fecha de consulta.</p>
      <ol class="libreta">
        <li v-for="o in recientesConFecha" :key="o.id">
          <RouterLink :to="`/producto/${o.product.id}`" class="libreta-fila">
            <span class="libreta-producto">{{ o.product.name }}</span>
            <span class="libreta-guia" aria-hidden="true" />
            <span class="libreta-precio">{{ formatPrecio(o.price, o.currency) }}</span>
            <span class="libreta-meta"><span class="libreta-tienda">{{ o.store.name }}</span>{{ formatConsultado(o.checked_at) }}</span>
          </RouterLink>
        </li>
      </ol>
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
