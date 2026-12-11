<!-- Mascota de DealMatch (iteración 16; VISUAL_BRIEF_MASCOT, DESIGN.md §7). Decorativa: el texto cercano ya lo dice.
     mono = versión monocromática para estados vacíos y de error. -->
<template>
  <img :src="mono ? '/marca/topo-mono.svg' : '/marca/topo-color.svg'" alt="" aria-hidden="true" class="mascota" />
</template>

<script setup>
defineProps({ mono: Boolean })
</script>
