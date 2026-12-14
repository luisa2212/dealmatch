<!-- Inicio (UI §2; Editorial Bento §4): buscador protagonista con búsquedas rápidas, bento de categorías
     y ofertas recientes en tarjetas horizontales. -->
<template>
  <div class="inicio">
    <section class="hero" aria-labelledby="hero-titulo">
      <div class="hero-texto">
        <p class="hero-antetitulo">Compara precios · Panamá</p>
        <h1 id="hero-titulo" class="t-display">¿Dónde está<br /><em>más barato?</em></h1>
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
        <span class="hero-mascota-etiqueta">Tu próxima búsqueda<br />empieza aquí.</span>
        <Mascota class="hero-mascota" :estado="enfocado ? 'atento' : 'reposo'" />
        <a class="hero-explorar" href="#categorias">Explora las categorías <span aria-hidden="true">↘</span></a>
      </div>
    </section>

    <section id="categorias" aria-labelledby="cat-titulo" class="bloque">
      <div class="bloque-cabecera">
        <h2 id="cat-titulo" class="t-h2">Explora por categoría</h2>
        <span class="t-meta">Encuentra por dónde empezar</span>
      </div>
      <EstadoVista :cargando="cats.cargando.value" :error="cats.error.value" :esqueletos="0" @reintentar="cats.cargar()">
        <nav aria-label="Categorías">
          <div class="bento">
            <template v-for="(c, i) in categoriasBento" :key="c.id">
              <EscenarioTopo v-if="i === 1" :activa="activa" :categorias="categoriasBento" />
              <RouterLink :to="`/categoria/${c.id}`" class="bento-bloque" :class="{ 'bento-destacado': i === 0 }"
                          @mouseenter="activa = c" @mouseleave="activa = null" @focus="activa = c" @blur="activa = null">
                <span class="bento-cabeza">
                  <span>
                    <span class="bento-titulo">{{ c.name }}</span>
                    <span v-if="c.product_count != null" class="bento-dato">
                      {{ plural(c.product_count, 'producto', 'productos') }} · {{ plural(c.offer_count, 'precio', 'precios') }}
                    </span>
                  </span>
                  <span class="bento-flecha" aria-hidden="true">→</span>
                </span>
                <span class="bento-pie">
                  <ul v-if="c.preview?.length" class="bento-miniaturas">
                    <li v-for="m in c.preview.slice(0, 3)" :key="m.id" class="bento-miniatura">
                      <ImagenProducto :src="m.image" :alt="m.name" />
                    </li>
                  </ul>
                  <span v-if="c.min_price != null" class="bento-desde">Desde {{ formatPrecio(c.min_price, c.currency) }}</span>
                </span>
              </RouterLink>
            </template>
            <EscenarioTopo v-if="categoriasBento.length === 1" :activa="activa" :categorias="categoriasBento" />
          </div>
        </nav>
      </EstadoVista>
    </section>

    <section v-if="recientesConFecha.length" aria-labelledby="rec-titulo" class="bloque">
      <div class="bloque-cabecera">
        <h2 id="rec-titulo" class="t-h2">Ofertas recientes</h2>
        <p class="t-meta">Los últimos precios que capturamos, cada uno con su fecha de consulta.</p>
      </div>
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
import EscenarioTopo from '@/components/EscenarioTopo.vue'
import PastillaAhorro from '@/components/PastillaAhorro.vue'
import { api } from '@/services/api'
import { usarCarga } from '@/services/usarCarga'
import { formatPrecio, formatConsultado } from '@/services/formato'

// Búsquedas que devuelven resultados con la captura actual de Panamá (propuesta, ajustable).
const RAPIDAS = ['Televisor', 'Tylenol', 'Essence', 'Hisense']
// Orden editorial: el escenario del topo sigue a la primera categoría.
const ORDEN = ['electronicos', 'supermercado', 'hogar', 'maquillaje', 'medicamentos']
const activa = ref(null)
const enfocado = ref(false)
const plural = (n, uno, varios) => `${n} ${n === 1 ? uno : varios}`
const cats = usarCarga(api.categorias)
const rec = usarCarga(api.recientes)
const categoriasBento = computed(() => {
  const l = cats.datos.value?.results ?? []
  const pos = (c) => (ORDEN.indexOf(c.slug) + 1 || ORDEN.length + 1)
  return [...l].sort((a, b) => pos(a) - pos(b))
})
const recientesConFecha = computed(() => (rec.datos.value?.results ?? []).filter((o) => o.checked_at && o.price != null && o.product))
onMounted(() => { cats.cargar(); rec.cargar() })
</script>
