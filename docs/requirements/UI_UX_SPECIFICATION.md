# Especificación de interfaz y experiencia de usuario

## 1. Páginas previstas

1. Inicio.
2. Resultados de búsqueda.
3. Exploración por categoría.
4. Detalle de producto.
5. Favoritos.
6. Acceso administrativo.
7. Panel administrativo.
8. Gestión de tiendas.
9. Gestión de categorías.
10. Gestión de productos y coincidencias.
11. Estado de recopilaciones y errores.

## 2. Inicio

Debe incluir:
- Encabezado con logotipo DealMatch.
- Buscador prominente.
- Acceso a categorías.
- Sección de ofertas recientes basada en los últimos datos recopilados.
- Tarjetas de productos.
- Acceso a favoritos.

No mostrar ofertas como “recientes” si los datos no tienen una fecha de consulta confiable.

## 3. Resultados

Presentar los productos en tarjetas. Cada tarjeta debe incluir:
- Imagen.
- Nombre.
- Marca/modelo cuando estén disponibles.
- Precio mínimo conocido.
- Cantidad de tiendas con oferta asociada, si existe.
- Indicador de mejor precio cuando corresponda.
- Acceso al detalle.

Filtros y ordenamientos deben corresponder a datos disponibles. No mostrar filtros que todavía no funcionen.

## 4. Detalle de producto

En escritorio:
- Imagen principal y galería, si hay imágenes disponibles.
- Nombre, descripción y especificaciones.
- Comparativa de tiendas en una columna lateral o panel adyacente.
- Historial de precios en una sección claramente identificada.

En móvil:
- El contenido se reorganiza en una sola columna.
- La comparativa aparece debajo de la información principal.
- Los controles mantienen tamaño táctil cómodo.

Cada oferta debe mostrar:
- Nombre y, si existe, logo de la tienda.
- Precio.
- Disponibilidad conocida.
- Fecha de última consulta.
- Enlace para visitar la tienda.

El precio más económico comparable debe tener una etiqueta visible como “Mejor precio”.

## 5. Favoritos

- Acción para agregar/quitar desde tarjetas y detalle.
- Página/listado de favoritos.
- Persistencia local en navegador.
- Si un producto deja de estar activo, mostrar un estado apropiado en vez de romper la vista.

## 6. Historial de precios

Mostrar evolución de precios con fechas y valores. Si existen varias tiendas, debe ser claro a qué oferta corresponde cada serie o registro. No presentar periodos sin datos como si fueran precios constantes.

## 7. Administración

El área administrativa debe permitir:
- Crear, editar y desactivar tiendas.
- Crear, editar y desactivar categorías.
- Consultar y editar productos canónicos.
- Revisar ofertas y coincidencias pendientes.
- Consultar ejecuciones de extracción.
- Consultar errores relevantes.

## 8. Estados de interfaz

Cada vista que carga información debe contemplar:
- Cargando.
- Datos disponibles.
- Sin resultados.
- Error recuperable.
- Datos no disponibles o desactualizados.

Los mensajes deben ser claros y no mostrar detalles técnicos internos.

## 9. Responsive

- Escritorio: aprovechar el espacio para presentar comparación al lado del producto.
- Tableta: reorganizar columnas según el ancho.
- Móvil: una columna, navegación compacta y comparativa apilada.
- Evitar scroll horizontal en páginas generales; tablas de ofertas deben adaptarse o transformarse en tarjetas.

## 10. Idioma y tema

- Español.
- Modo claro únicamente para el MVP.
