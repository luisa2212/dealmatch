<!-- Escenario central del bento (fase 8): el topo reacciona a la categoría con hover o foco.
     Solo muestra datos reales de la API; si no hay ahorro calculable, no se dice un porcentaje. -->
<template>
  <div class="escenario" data-testid="escenario-topo" :data-estado="activa ? activa.slug : 'reposo'">
    <div class="escenario-figura">
      <span class="escenario-efecto" aria-hidden="true" />
      <img v-if="activa && ILUSTRACIONES.has(activa.slug)" :key="activa.slug" class="escenario-topo-img"
           :src="`/topo/${activa.slug}.webp`" alt="" width="140" height="140" />
      <Mascota v-else estado="reposo" />
    </div>
    <p class="escenario-texto" aria-live="polite">
      <template v-if="activa">
        <strong>{{ activa.name }}</strong>
        <span v-if="activa.max_savings_pct != null">Ahorra hasta {{ activa.max_savings_pct }}% comparando tiendas</span>
        <span v-else>{{ activa.product_count }} productos con precio en varias tiendas</span>
      </template>
      <template v-else>
        <strong>Explora precios reales en Panamá</strong>
        <span>{{ totalPrecios }} precios comparados</span>
      </template>
    </p>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import Mascota from '@/components/Mascota.vue'

const props = defineProps({ activa: { type: Object, default: null }, categorias: { type: Array, default: () => [] } })
// Ilustraciones del cliente (fase 8), una por categoría.
const ILUSTRACIONES = new Set(['electronicos', 'supermercado', 'hogar', 'maquillaje', 'medicamentos'])
const totalPrecios = computed(() => props.categorias.reduce((n, c) => n + (c.offer_count ?? 0), 0))
</script>
