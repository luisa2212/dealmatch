<!-- Detalle de producto (UI §4, RF-05…RF-11, RF-18; DESIGN.md §8.4). -->
<template>
  <EstadoVista :cargando="d.cargando.value" :error="d.error.value" :esqueletos="2" @reintentar="cargar">
    <article v-if="p" class="detalle">
      <nav class="migas t-meta" aria-label="Ruta de navegación">
        <ol>
          <li><RouterLink to="/">Inicio</RouterLink></li>
          <li v-if="p.category"><RouterLink :to="`/categoria/${p.category.id}`">{{ p.category.name }}</RouterLink></li>
          <li><span aria-current="page">{{ p.name }}</span></li>
        </ol>
      </nav>
      <header class="detalle-cabecera">
        <h1 class="t-h1">{{ p.name }}</h1>
        <p v-if="marcaModelo" class="t-meta">{{ marcaModelo }}</p>
        <nav class="detalle-secciones" aria-label="En este producto">
          <a href="#comparar-tiendas">Comparar tiendas</a>
          <a href="#specs">Especificaciones</a>
          <a v-if="h.datos.value" href="#historial">Historial de precios</a>
        </nav>
        <p v-if="mejor" class="resumen-mejor">
          <span class="t-precio-xl">{{ formatPrecio(mejor.price, mejor.currency) }}</span>
          <span class="resumen-tienda">en {{ mejor.store.name }}</span>
          <PastillaAhorro etiqueta="Mejor precio" />
        </p>
      </header>
      <div class="detalle-columnas">
        <div class="detalle-info">
          <div class="detalle-imagen"><ImagenProducto :src="imagenActual" :alt="p.name" :categoria-slug="p.category?.slug ?? ''" /></div>
          <div v-if="p.images.length > 1" class="galeria" data-testid="galeria" aria-label="Galería de imágenes">
            <button v-for="(img, i) in p.images" :key="img" type="button" :aria-label="`Ver imagen ${i + 1} de ${p.images.length}`"
                    :aria-pressed="i === imagen ? 'true' : 'false'" @click="imagen = i"><img :src="img" alt="" /></button>
          </div>
          <BotonFavorito :id="p.id" con-texto />
          <p v-if="p.description" class="descripcion">{{ p.description }}</p>
          <section aria-labelledby="specs" class="especificaciones">
            <h2 id="specs" class="t-h2">Especificaciones</h2>
            <dl v-if="p.specifications.length">
              <template v-for="s in p.specifications" :key="s.key"><dt>{{ s.key }}</dt><dd>{{ s.value }}</dd></template>
            </dl>
            <p v-else class="t-meta">No hay especificaciones disponibles.</p>
          </section>
        </div>
        <aside id="comparar-tiendas" class="detalle-ofertas" tabindex="0" aria-label="Comparación de precios; panel desplazable en escritorio">
          <ListaOfertas v-if="p.comparison?.offers?.length" :comparacion="p.comparison" />
          <p v-else class="t-meta">Todavía no hay precios de tiendas para este producto.</p>
        </aside>
      </div>
      <HistorialPrecios v-if="h.datos.value" :registros="h.datos.value.results" />
      <p v-else-if="h.error.value" class="t-meta">No pudimos cargar el historial de precios.</p>
    </article>
  </EstadoVista>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import EstadoVista from '@/components/EstadoVista.vue'
import ImagenProducto from '@/components/ImagenProducto.vue'
import BotonFavorito from '@/components/BotonFavorito.vue'
import PastillaAhorro from '@/components/PastillaAhorro.vue'
import ListaOfertas from '@/components/ListaOfertas.vue'
import HistorialPrecios from '@/components/HistorialPrecios.vue'
import { api } from '@/services/api'
import { usarCarga } from '@/services/usarCarga'
import { formatPrecio } from '@/services/formato'

const route = useRoute()
const d = usarCarga(api.producto)
const h = usarCarga(api.historial)
const imagen = ref(0)
const p = computed(() => d.datos.value)
const imagenActual = computed(() => p.value?.images?.[imagen.value] ?? null)
const marcaModelo = computed(() => [p.value?.brand, p.value?.model].filter((x) => x && String(x).trim()).join(', '))
// La interfaz no decide el Mejor precio: usa la oferta marcada por el backend (T-FE-064).
const mejor = computed(() => p.value?.comparison?.offers?.find((o) => o.is_best_price) ?? null)
const cargar = () => { imagen.value = 0; d.cargar(route.params.id); h.cargar(route.params.id) }
watch(() => route.params.id, cargar, { immediate: true })
</script>
