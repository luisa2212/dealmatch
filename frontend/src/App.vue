<template>
  <v-app>
    <a href="#contenido" class="saltar">Saltar al contenido</a>
    <header class="encabezado" @keydown.esc="cerrarMenu">
      <div class="contenedor encabezado-fila">
        <RouterLink to="/" class="logo">
          <img class="logo-horizontal" src="/marca/logo-horizontal.svg" alt="DealMatch — inicio" />
        </RouterLink>
        <Buscador v-if="route.name !== 'inicio'" compacto class="encabezado-buscador" />
        <nav id="navegacion-principal" class="nav" :class="{ abierto: menu }" aria-label="Principal">
          <RouterLink to="/" :aria-current="route.path === '/' && !route.hash ? 'page' : 'false'" @click="menu = false">Inicio</RouterLink>
          <RouterLink to="/#categorias" :aria-current="route.path === '/' && route.hash === '#categorias' ? 'location' : 'false'" @click="menu = false">Categorías</RouterLink>
          <RouterLink to="/favoritos" class="nav-favoritos" @click="menu = false">
            Favoritos <span class="contador" data-testid="contador-favoritos" :aria-label="`${favoritos.total} guardados`">{{ favoritos.total }}</span>
          </RouterLink>
        </nav>
        <button ref="botonMenu" type="button" class="btn-menu" aria-controls="navegacion-principal" :aria-expanded="menu ? 'true' : 'false'" :aria-label="menu ? 'Cerrar menú' : 'Abrir menú'" @click="menu = !menu">
          <svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16" stroke="currentColor" stroke-width="2" stroke-linecap="round" /></svg>
        </button>
      </div>
    </header>
    <v-main id="contenido" tabindex="-1">
      <div class="contenedor"><router-view /></div>
    </v-main>
    <footer class="pie t-meta">
      <div class="contenedor pie-contenido">
        <div class="pie-presentacion">
          <RouterLink to="/" class="pie-marca">DealMatch</RouterLink>
          <p>Compara precios de tiendas en Panamá.</p>
        </div>
        <nav class="pie-nav" aria-label="Navegación del pie">
          <RouterLink to="/">Inicio</RouterLink>
          <RouterLink to="/#categorias">Categorías</RouterLink>
          <RouterLink to="/favoritos">Favoritos</RouterLink>
        </nav>
        <div class="pie-fuentes">
          <h2>Sobre los precios</h2>
          <p>Precios capturados una sola vez para esta demostración, cada uno con su fecha de consulta.</p>
          <p>Fuentes: páginas públicas de tiendas en Panamá y datos abiertos de ACODECO.</p>
        </div>
      </div>
    </footer>
  </v-app>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import Buscador from '@/components/Buscador.vue'
import { useFavoritos } from '@/stores/favoritos'

const route = useRoute()
const favoritos = useFavoritos()
const menu = ref(false)
const botonMenu = ref(null)
function cerrarMenu() {
  if (!menu.value) return
  menu.value = false
  botonMenu.value?.focus()
}
watch(() => route.fullPath, () => { menu.value = false })
</script>
