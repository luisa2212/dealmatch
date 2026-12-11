<template>
  <button type="button" class="btn-favorito" :class="{ activo, 'con-texto': conTexto }" data-testid="favorito"
          :aria-pressed="activo ? 'true' : 'false'" :aria-label="etiqueta" @click.stop.prevent="favoritos.alternar(id)">
    <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" focusable="false">
      <path d="M12 20.5s-7.5-4.6-7.5-10.2A4.3 4.3 0 0 1 12 7.6a4.3 4.3 0 0 1 7.5 2.7c0 5.6-7.5 10.2-7.5 10.2z"
            :fill="activo ? 'currentColor' : 'none'" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" />
    </svg>
    <span v-if="conTexto" aria-hidden="true">{{ activo ? 'Guardado en favoritos' : 'Guardar en favoritos' }}</span>
  </button>
</template>

<script setup>
import { computed } from 'vue'
import { useFavoritos } from '@/stores/favoritos'

const props = defineProps({ id: { type: [Number, String], required: true }, conTexto: Boolean })
const favoritos = useFavoritos()
const activo = computed(() => favoritos.es(props.id))
const etiqueta = computed(() => (activo.value ? 'Quitar de favoritos' : 'Guardar en favoritos'))
</script>
