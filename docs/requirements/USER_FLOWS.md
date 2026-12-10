# Flujos de usuario

## 1. Buscar un producto

1. El usuario entra a la página de inicio.
2. Escribe el nombre o palabras clave en el buscador, o selecciona una categoría.
3. DealMatch consulta los productos almacenados.
4. Se muestran tarjetas con imagen, nombre y precio disponible.
5. El usuario puede abrir el detalle de un producto.

## 2. Explorar por categoría

1. El usuario selecciona una categoría.
2. DealMatch muestra los productos asociados.
3. El usuario puede abrir un producto para consultar sus ofertas.

## 3. Comparar un producto

1. El usuario abre el detalle del producto.
2. La página presenta la imagen, descripción y especificaciones.
3. En una sección lateral (o debajo en pantallas pequeñas) aparece la lista de tiendas.
4. Cada oferta muestra tienda, precio, disponibilidad conocida y fecha de última consulta.
5. La oferta de menor precio comparable se destaca.
6. El usuario selecciona el enlace para visitar la tienda.

## 4. Consultar historial de precios

1. El usuario abre el detalle de un producto.
2. Accede a la sección de historial.
3. DealMatch presenta los registros históricos disponibles de las ofertas asociadas.
4. El usuario puede entender cómo ha cambiado el precio a lo largo del tiempo.

## 5. Gestionar favoritos

Para el MVP, los favoritos se guardan localmente en el navegador, sin crear una cuenta. El usuario puede marcar o desmarcar un producto y consultar su lista de favoritos desde el mismo navegador.

Limitación: los favoritos no se sincronizan entre dispositivos ni navegadores y pueden perderse si se borra el almacenamiento del navegador.

## 6. Flujo administrativo

1. El administrador accede al área de administración.
2. Gestiona tiendas y sus datos básicos.
3. Gestiona categorías.
4. Consulta productos y ofertas recopiladas.
5. Revisa coincidencias de productos dudosas.
6. Puede corregir asociaciones o mantener productos separados.
7. Consulta el estado de las recopilaciones y los errores registrados.

## 7. Autenticación administrativa

Se contempla acceso administrativo mediante Google, sujeto a la configuración de credenciales OAuth y a la integración técnica que se elija. No se crearán cuentas generales para compradores en el MVP.

**Pendiente de confirmar:** mecanismo exacto de autenticación Google y lista de correos autorizados. No se debe permitir que cualquier cuenta Google obtenga privilegios administrativos.
