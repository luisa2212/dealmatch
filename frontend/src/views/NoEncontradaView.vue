<template>
  <div class="estado-vacio">
    <Mascota estado="confundido" class="mascota-vacio" />
    <h1 class="t-h1">No encontramos esta página</h1>
    <RouterLink to="/" class="btn btn-secundario">Volver al inicio</RouterLink>
  </div>
</template>
<script setup>
import Mascota from '@/components/Mascota.vue'
</script>
