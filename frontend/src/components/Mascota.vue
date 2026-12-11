<!-- Mascota de DealMatch en SVG en línea para poder animarla (Editorial Bento §5; VISUAL_BRIEF_MASCOT).
     Estados: reposo (parpadeo y lupa que se mece), atento (mira al buscador), buscando (cargando)
     y confundido (sin resultados, con signo de interrogación). Decorativa: el texto cercano ya lo dice.
     prefers-reduced-motion desactiva toda la animación (hoja editorial-bento.css). -->
<template>
  <svg class="mascota" :class="{ mono }" :data-estado="estado" viewBox="0 0 132 120" aria-hidden="true" focusable="false">
    <g stroke-linecap="round" stroke-linejoin="round">
      <g data-parte="cuerpo">
        <ellipse cx="47" cy="111" rx="10" ry="4.5" fill="#D9A79A" stroke="#2E221C" stroke-width="2" />
        <ellipse cx="72" cy="111" rx="10" ry="4.5" fill="#D9A79A" stroke="#2E221C" stroke-width="2" />
        <path d="M59 24 C83 23 97 46 97 74 C98 98 82 111 59 111 C37 111 21 99 22 74 C22 47 36 24 59 24 Z" fill="#6F5444" stroke="#2E221C" stroke-width="2.6" />
        <path d="M42 86 C42 74 76 74 76 86 C77 100 68 106 59 106 C50 106 41 100 42 86 Z" fill="#F1E6DA" />
        <path d="M50 29 l-2 -5 M59 27 l0 -6 M68 29 l2 -5" fill="none" stroke="#2E221C" stroke-width="2" />
      </g>
      <g data-parte="lentes">
        <path d="M33 50 L24 47 M85 50 L94 47" fill="none" stroke="#9A6B1C" stroke-width="2.4" />
        <circle cx="45" cy="51" r="12" fill="#FFFFFF" stroke="#9A6B1C" stroke-width="3" />
        <circle cx="73" cy="51" r="12" fill="#FFFFFF" stroke="#9A6B1C" stroke-width="3" />
        <path d="M57 51 Q59 47.5 61 51" fill="none" stroke="#9A6B1C" stroke-width="2.6" />
      </g>
      <g data-parte="ojos">
        <circle cx="46.5" cy="53" r="3.4" fill="#2E221C" /><circle cx="71.5" cy="53" r="3.4" fill="#2E221C" />
        <circle cx="47.6" cy="51.8" r="1.1" fill="#FFFFFF" /><circle cx="72.6" cy="51.8" r="1.1" fill="#FFFFFF" />
      </g>
      <g data-parte="hocico">
        <ellipse cx="59" cy="68" rx="8.5" ry="6.5" fill="#D9A79A" stroke="#2E221C" stroke-width="2.2" />
        <path d="M53 77.5 Q59 82 65 77.5" fill="none" stroke="#2E221C" stroke-width="2" />
      </g>
      <ellipse cx="35" cy="90" rx="6.5" ry="5" fill="#D9A79A" stroke="#2E221C" stroke-width="2" />
      <g data-parte="lupa">
        <path d="M86 85 L95 74" fill="none" stroke="#2E221C" stroke-width="4.5" />
        <circle cx="102" cy="64" r="12.5" fill="#FFFFFF" stroke="#9A6B1C" stroke-width="3.4" />
        <path d="M96 58 Q99 55 103 55.5" fill="none" stroke="#9A6B1C" stroke-width="1.8" />
        <ellipse cx="84" cy="88" rx="6.5" ry="5" fill="#D9A79A" stroke="#2E221C" stroke-width="2" />
      </g>
      <g v-if="estado === 'confundido'" data-parte="duda">
        <path d="M112 14 C112 6 126 6 126 14 C126 20 119 20 119 26" fill="none" stroke="#146C43" stroke-width="3.2" />
        <circle cx="119" cy="33" r="2.2" fill="#146C43" />
      </g>
    </g>
  </svg>
</template>

<script setup>
defineProps({
  estado: { type: String, default: 'reposo', validator: (v) => ['reposo', 'atento', 'buscando', 'confundido'].includes(v) },
  mono: Boolean,
})
</script>
