<!-- Plantilla compartida de resultados y categoría (DESIGN.md §8.3). -->
<template>
  <div class="listado">
    <div class="listado-cabecera">
      <slot name="encabezado">
        <h1 class="t-h1"><slot name="titulo" :total="datos?.count ?? 0" /></h1>
      </slot>
      <label class="orden">
        <span>Ordenar por</span>
        <select data-testid="orden" :value="orden" @change="$emit('ordenar', $event.target.value)">
          <option value="">Relevancia</option>
          <option value="price">Precio: menor a mayor</option>
          <option value="-price">Precio: mayor a menor</option>
          <option value="name">Nombre: A–Z</option>
          <option value="-name">Nombre: Z–A</option>
        </select>
      </label>
    </div>
    <EstadoVista :cargando="cargando" :error="error" :vacio="!!datos && !datos.results.length" :esqueletos="8" @reintentar="$emit('reintentar')">
      <template #vacio><slot name="vacio" /></template>
      <div class="rejilla">
        <TarjetaProducto v-for="p in datos?.results ?? []" :key="p.id" :producto="p" :categoria-slug="categoriaSlug" />
      </div>
      <Paginacion :pagina="datos?.page ?? 1" :paginas="datos?.num_pages ?? 1" @ir="$emit('pagina', $event)" />
    </EstadoVista>
  </div>
</template>

<script setup>
import EstadoVista from './EstadoVista.vue'
import TarjetaProducto from './TarjetaProducto.vue'
import Paginacion from './Paginacion.vue'
defineProps({ datos: Object, cargando: Boolean, error: Object, orden: { type: String, default: '' }, categoriaSlug: { type: String, default: '' } })
defineEmits(['ordenar', 'pagina', 'reintentar'])
</script>
