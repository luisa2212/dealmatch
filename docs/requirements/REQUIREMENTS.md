# Requisitos del sistema

## 1. Requisitos funcionales

| ID | Requisito |
|---|---|
| RF-01 | El usuario podrá buscar productos por nombre o palabras clave. |
| RF-02 | El usuario podrá explorar productos por categoría. |
| RF-03 | El sistema mostrará resultados mediante tarjetas de producto. |
| RF-04 | Cada tarjeta mostrará como mínimo imagen, nombre y precio de referencia disponible. |
| RF-05 | El usuario podrá abrir el detalle de un producto. |
| RF-06 | El detalle mostrará imagen, descripción y especificaciones disponibles. |
| RF-07 | El detalle mostrará una lista de tiendas que ofrecen el producto y sus precios recopilados. |
| RF-08 | El sistema destacará el precio más económico entre ofertas comparables y vigentes según los datos disponibles. |
| RF-09 | El usuario podrá abrir el enlace del producto en la tienda externa. |
| RF-10 | El sistema conservará registros históricos de los precios detectados. |
| RF-11 | El usuario podrá consultar el historial de precios de un producto. |
| RF-12 | El usuario podrá guardar y quitar productos de favoritos. |
| RF-13 | El panel administrativo permitirá gestionar tiendas. |
| RF-14 | El panel administrativo permitirá gestionar categorías. |
| RF-15 | El panel administrativo permitirá revisar y gestionar productos y sus coincidencias. |
| RF-16 | El panel administrativo permitirá consultar información de las recopilaciones y errores relevantes. |
| RF-17 | El sistema actualizará los precios mediante tareas programadas en segundo plano. |
| RF-18 | El sistema mostrará la fecha y hora de la última consulta del precio cuando esté disponible. |

## 2. Requisitos no funcionales

- RNF-01: la interfaz será responsive para escritorio, tableta y móvil.
- RNF-02: la interfaz inicial estará en español y tendrá modo claro.
- RNF-03: el sistema estará organizado como monolito modular en un solo repositorio.
- RNF-04: los módulos deberán mantener responsabilidades separadas.
- RNF-05: las operaciones de extracción y actualización no deben bloquear las búsquedas normales.
- RNF-06: los errores importantes deben registrarse con contexto suficiente para identificar módulo, operación y tienda.
- RNF-07: no se deben mostrar como equivalentes productos con variantes incompatibles.
- RNF-08: las credenciales y configuraciones sensibles no deben guardarse en el repositorio.
- RNF-09: los datos de precios deben conservar su moneda y fecha de consulta.
- RNF-10: se debe respetar las condiciones de acceso, términos de uso, límites técnicos y restricciones de cada sitio web.

## 3. Reglas de negocio

1. La moneda inicial de referencia será el dólar estadounidense (USD), utilizada en Panamá.
2. Cada precio debe estar asociado a una tienda, una oferta/listado de tienda y una fecha de consulta.
3. El precio más bajo solo se destacará entre ofertas del mismo producto o de una coincidencia aprobada.
4. Si no se puede confirmar una característica importante, la coincidencia debe quedar pendiente de revisión o mantenerse separada.
5. Los precios no deben presentarse como tiempo real: deben acompañarse de su fecha de última consulta.
6. El enlace de compra dirige a la página externa de la tienda.
7. El costo de envío, impuestos u otros cargos solo se incorporará a la comparación si la fuente lo proporciona de forma clara y comparable. No se debe asumir que el precio publicado es el costo final.
8. La disponibilidad se mostrará como dato de la tienda cuando pueda recopilarse; si no se conoce, se indicará como no disponible/no confirmado, no como agotado.

## 4. Categorías iniciales

- Tecnología y electrónica.
- Computadoras y accesorios.
- Electrodomésticos.
- Hogar y muebles.
- Belleza y cuidado personal.

Las categorías se administrarán mediante datos, no mediante lógica rígida en el código.

## 5. Criterios de aceptación generales

- Una búsqueda devuelve productos relevantes o un estado vacío comprensible.
- Un detalle de producto permite comparar ofertas asociadas al producto.
- La oferta más económica se identifica claramente sin ocultar las demás.
- El usuario puede acceder a la tienda de origen.
- El historial muestra fechas y valores guardados.
- Los favoritos se conservan en el navegador para el MVP, sin requerir una cuenta.
- El administrador puede mantener la información principal y revisar coincidencias dudosas.
- Los errores de extracción no detienen las demás tiendas ni inutilizan la aplicación.
