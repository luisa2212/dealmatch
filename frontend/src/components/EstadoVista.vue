<!-- Estados de interfaz (UI §8, DESIGN.md §9): cargando, error recuperable y vacío. -->
<template>
  <div v-if="cargando" class="estado-cargando" aria-busy="true" aria-live="polite">
    <span class="solo-lectores">Cargando</span>
    <div class="estado-buscando"><Mascota estado="buscando" class="mascota-vacio" /><p class="t-meta">Buscando precios…</p></div>
    <div class="rejilla"><div v-for="n in esqueletos" :key="n" class="esqueleto" /></div>
  </div>
  <div v-else-if="error" class="estado-error" role="alert">
    <p>{{ mensajeError(error) }}</p>
    <button v-if="error.tipo !== 'inactivo' && error.tipo !== 'no_encontrado'" type="button" class="btn btn-secundario" @click="$emit('reintentar')">Reintentar</button>
    <RouterLink v-else to="/" class="btn btn-secundario">Volver al inicio</RouterLink>
  </div>
  <div v-else-if="vacio" class="estado-vacio">
    <Mascota estado="confundido" class="mascota-vacio" />
    <slot name="vacio" />
  </div>
  <slot v-else />
</template>

<script setup>
import { mensajeError } from '@/services/api'
import Mascota from './Mascota.vue'
defineProps({ cargando: Boolean, error: Object, vacio: Boolean, esqueletos: { type: Number, default: 4 } })
defineEmits(['reintentar'])
</script>
