<!-- Inicio (UI §2; Editorial Bento §4): buscador protagonista con búsquedas rápidas, bento de categorías
     y ofertas recientes en tarjetas horizontales. -->
<template>
  <div class="inicio">
    <section class="hero" aria-labelledby="hero-titulo">
      <div class="hero-texto">
        <h1 id="hero-titulo" class="t-display">¿Dónde está más barato?</h1>
        <p class="hero-bajada">Busca un producto y compara lo que cobran las tiendas de Panamá, con la fecha de cada precio.</p>
        <Buscador @enfoque="(v) => (enfocado = v)" />
        <div class="rapidas">
          <span class="t-meta">Prueba con</span>
          <ul aria-label="Búsquedas rápidas">
            <li v-for="b in RAPIDAS" :key="b">
              <RouterLink :to="`/buscar?q=${encodeURIComponent(b)}`" class="chip" data-testid="busqueda-rapida">{{ b }}</RouterLink>
            </li>
          </ul>
        </div>
      </div>
      <div class="hero-mascota-marco">
        <Mascota class="hero-mascota" :estado="enfocado ? 'atento' : 'reposo'" />
      </div>
    </section>

    <section id="categorias" aria-labelledby="cat-titulo" class="bloque">
      <h2 id="cat-titulo" class="t-h2">Explora por categoría</h2>
      <EstadoVista :cargando="cats.cargando.value" :error="cats.error.value" :esqueletos="0" @reintentar="cats.cargar()">
        <nav aria-label="Categorías">
          <div class="bento">
            <RouterLink v-for="c in categoriasBento" :key="c.id" :to="`/categoria/${c.id}`"
                        class="bento-bloque" :class="{ 'bento-grande': GRANDES.has(c.slug) }">
              <IconoCategoria :slug="c.slug" />
              <span class="bento-titulo">{{ c.name }}</span>
              <span v-if="c.product_count != null" class="bento-dato">
                <span>{{ plural(c.product_count, 'producto', 'productos') }}</span>
                <span>{{ plural(c.offer_count, 'precio comparado', 'precios comparados') }}</span>
              </span>
            </RouterLink>
          </div>
        </nav>
      </EstadoVista>
    </section>

    <section v-if="recientesConFecha.length" aria-labelledby="rec-titulo" class="bloque">
      <h2 id="rec-titulo" class="t-h2">Ofertas recientes</h2>
      <p class="t-meta bloque-bajada">Los últimos precios que capturamos, cada uno con su fecha de consulta.</p>
      <ul class="recientes">
        <li v-for="o in recientesConFecha" :key="o.id">
          <RouterLink :to="`/producto/${o.product.id}`" class="reciente" data-testid="oferta-reciente">
            <span class="reciente-miniatura"><ImagenProducto :src="o.product.image" :alt="o.product.name" /></span>
            <span class="reciente-cuerpo">
              <span class="reciente-nombre dos-lineas">{{ o.product.name }}</span>
              <span class="t-meta"><strong class="reciente-tienda">{{ o.store.name }}</strong></span>
              <span class="t-meta">{{ formatConsultado(o.checked_at) }}</span>
            </span>
            <span class="reciente-precio">
              <span class="t-precio">{{ formatPrecio(o.price, o.currency) }}</span>
              <PastillaAhorro v-if="o.is_best_price" />
            </span>
          </RouterLink>
        </li>
      </ul>
    </section>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import Buscador from '@/components/Buscador.vue'
import Mascota from '@/components/Mascota.vue'
import EstadoVista from '@/components/EstadoVista.vue'
import ImagenProducto from '@/components/ImagenProducto.vue'
import IconoCategoria from '@/components/IconoCategoria.vue'
import PastillaAhorro from '@/components/PastillaAhorro.vue'
import { api } from '@/services/api'
import { usarCarga } from '@/services/usarCarga'
import { formatPrecio, formatConsultado } from '@/services/formato'

// Búsquedas que devuelven resultados con la captura actual de Panamá (propuesta, ajustable).
const RAPIDAS = ['Televisor', 'Tylenol', 'Essence', 'Hisense']
// Las más buscadas reciben más espacio en el bento (Editorial Bento §4).
const GRANDES = new Set(['supermercado', 'electronicos'])
const enfocado = ref(false)
const plural = (n, uno, varios) => `${n} ${n === 1 ? uno : varios}`
const cats = usarCarga(api.categorias)
const rec = usarCarga(api.recientes)
const categoriasBento = computed(() => {
  const l = cats.datos.value?.results ?? []
  return [...l.filter((c) => GRANDES.has(c.slug)), ...l.filter((c) => !GRANDES.has(c.slug))]
})
const recientesConFecha = computed(() => (rec.datos.value?.results ?? []).filter((o) => o.checked_at && o.price != null && o.product))
onMounted(() => { cats.cargar(); rec.cargar() })
</script>
