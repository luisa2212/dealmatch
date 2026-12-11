<template>
  <v-app>
    <a href="#contenido" class="saltar">Saltar al contenido</a>
    <header class="encabezado">
      <div class="contenedor encabezado-fila">
        <RouterLink to="/" class="logo">
          <picture>
            <source media="(max-width: 600px)" srcset="/marca/logo-compacto.svg" />
            <img class="logo-horizontal" src="/marca/logo-horizontal.svg" alt="DealMatch" />
          </picture>
        </RouterLink>
        <Buscador v-if="route.name !== 'inicio'" compacto class="encabezado-buscador" />
        <nav class="nav" :class="{ abierto: menu }" aria-label="Principal">
          <RouterLink to="/#categorias" @click="menu = false">Categorías</RouterLink>
          <RouterLink to="/favoritos" class="nav-favoritos" @click="menu = false">
            Favoritos <span class="contador" data-testid="contador-favoritos" :aria-label="`${favoritos.total} guardados`">{{ favoritos.total }}</span>
          </RouterLink>
        </nav>
        <button type="button" class="btn-menu" :aria-expanded="menu ? 'true' : 'false'" aria-label="Abrir menú" @click="menu = !menu">
          <svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16" stroke="currentColor" stroke-width="2" stroke-linecap="round" /></svg>
        </button>
      </div>
    </header>
    <v-main id="contenido" tabindex="-1">
      <div class="contenedor"><router-view /></div>
    </v-main>
    <footer class="pie t-meta">
      <div class="contenedor">
        Precios capturados una sola vez para esta demostración, cada uno con su fecha de consulta.
        Fuentes: páginas públicas de tiendas en Panamá y datos abiertos de ACODECO.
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
watch(() => route.fullPath, () => { menu.value = false })
</script>
