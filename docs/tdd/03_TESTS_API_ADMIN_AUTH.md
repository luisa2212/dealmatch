# 03 — Tests de API REST, administración y autenticación

> Base: SYSTEM_ARCHITECTURE §3, §6; REQUIREMENTS RF-01…RF-18; USER_FLOWS §6–§7; UI_UX §7.
> Nivel: **C** (contrato API) e **I** (integración). Los nombres de rutas son **propuestos**; el contrato (forma y comportamiento) es lo que se prueba.

---

## 1. Contrato de la API pública — T-API

| ID | Nivel | Traza | Dado / Cuando / Entonces |
|---|---|---|---|
| T-API-001 | C | RF-01, RF-03, RF-04 | **Cuando** se pide la búsqueda de productos con texto, **entonces** 200 y cada elemento incluye: id, nombre, imagen (o nulo), marca/modelo (o nulo), precio mínimo conocido + moneda, cantidad de tiendas, indicador de mejor precio aplicable, fecha de última consulta del precio mostrado. |
| T-API-002 | C | CA | **Cuando** la búsqueda no tiene resultados, **entonces** 200 con lista vacía (no 404). |
| T-API-003 | C | RF-02 | **Cuando** se piden categorías, **entonces** solo activas, con id, nombre y slug. |
| T-API-004 | C | RF-02 | **Cuando** se piden productos por categoría inexistente, **entonces** 404 con mensaje en español sin detalles técnicos. |
| T-API-005 | C | RF-05, RF-06 | **Cuando** se pide detalle de producto, **entonces** incluye imágenes, descripción, especificaciones (campos ausentes como vacíos/nulos explícitos). |
| T-API-006 | C | RF-07, RF-18, FLUJO-3 | **Cuando** se pide detalle, **entonces** incluye lista de ofertas con: tienda (nombre, logo opcional), precio, moneda, disponibilidad (`disponible` / `agotado` / `no_confirmado`), fecha/hora de última consulta, URL externa, indicador `mejor_precio`. |
| T-API-007 | C | RF-08, RN-3 | **Dado** el fixture P1, **cuando** se pide detalle, **entonces** exactamente una oferta tiene `mejor_precio=true` (Tienda B) y no aparecen ofertas pendientes/rechazadas. |
| T-API-008 | C | RN-5 | **Entonces** ninguna respuesta de precio carece de fecha de consulta; ningún campo ni texto de la API afirma "tiempo real". |
| T-API-009 | C | RF-11 | **Cuando** se pide historial del producto, **entonces** registros con fecha, valor, moneda y oferta/tienda de origen, ordenados por fecha. |
| T-API-010 | C | UI §5 | **Cuando** se pide un producto desactivado, **entonces** respuesta identificable como "inactivo" (p. ej. 410 o 200 con estado) que el frontend pueda mostrar sin romperse. **Fijado en iteración 8: 410 con `status: "inactivo"`.** |
| T-API-011 | C | RF-05 | **Cuando** se pide un producto inexistente, **entonces** 404. |
| T-API-012 | C | UI §2 | **Cuando** se piden ofertas recientes para inicio, **entonces** solo se incluyen ofertas con fecha de consulta confiable, ordenadas por más reciente. |
| T-API-013 | C | RNF-02, UI §8 | **Dado** cualquier error 4xx/5xx, **entonces** el cuerpo contiene mensaje en español y no trazas, SQL, rutas ni nombres internos. |
| T-API-014 | C | USER_FLOWS §7, ARQ §5 | **Entonces** no existen endpoints de registro/inicio de sesión de compradores ni de favoritos de servidor (respuesta 404 a rutas típicas). |
| T-API-015 | C | Seguridad | **Dado** un usuario anónimo, **cuando** intenta métodos de escritura (POST/PUT/PATCH/DELETE) sobre la API pública, **entonces** 401/403/405. |
| T-API-016 | C | RF-09, RN-6 | **Entonces** la URL de compra devuelta es la URL externa de la tienda (no un proxy interno que oculte el destino). |
| T-API-017 | C | Consistencia | **Dado** un producto, **entonces** el "precio mínimo" de la tarjeta (T-API-001) coincide con el precio de la oferta marcada `mejor_precio` en el detalle (T-API-006). |

---

## 2. Autenticación administrativa — T-AUT

| ID | Nivel | Traza | Dado / Cuando / Entonces |
|---|---|---|---|
| T-AUT-001 | I | USER_FLOWS §7 | **Dado** una cuenta Google **no** incluida en la lista autorizada, **cuando** inicia sesión, **entonces** no obtiene privilegios administrativos y ve un mensaje de acceso denegado. |
| T-AUT-002 | I | USER_FLOWS §7 | **Dado** una cuenta Google incluida en la lista autorizada, **cuando** inicia sesión, **entonces** accede al área administrativa. |
| T-AUT-003 | I | USER_FLOWS §7 | **Dado** un correo autorizado que se retira de la lista, **cuando** intenta un nuevo acceso, **entonces** se le niega. |
| T-AUT-004 | I | RNF-08 | **Entonces** la lista de correos y las credenciales OAuth se leen de configuración/entorno, no del repositorio. |
| T-AUT-005 | I | Seguridad | **Dado** un usuario anónimo, **cuando** accede a cualquier ruta del panel administrativo, **entonces** se redirige al acceso administrativo. |
| T-AUT-006 | I | USER_FLOWS §7 | **Dado** el dominio del correo coincide pero el correo exacto no está en la lista, **entonces** se deniega (no se autoriza por dominio salvo decisión explícita — D-06). |
| T-AUT-007 | — | D-06 | Mecanismo exacto (proveedor/biblioteca OAuth): **PENDIENTE-DECISIÓN**. Los tests T-AUT-001…006 se escriben contra una interfaz de "verificador de identidad" simulada, independientes del proveedor. |

---

## 3. Panel administrativo — T-ADM

| ID | Nivel | Traza | Dado / Cuando / Entonces |
|---|---|---|---|
| T-ADM-001 | I | RF-13, UI §7 | **Dado** un admin, **cuando** crea una tienda, **entonces** aparece en el listado de tiendas. |
| T-ADM-002 | I | RF-13 | **Cuando** edita nombre/logo/URL/configuración de fuente, **entonces** se persiste. |
| T-ADM-003 | I | RF-13, UI §7 | **Cuando** desactiva una tienda, **entonces** se mantiene en BD, deja de participar en comparación y recopilación (ver T-STO-002). |
| T-ADM-004 | I | RF-14 | **Cuando** crea, edita y desactiva categorías, **entonces** el sitio público refleja los cambios. |
| T-ADM-005 | I | RF-15, UI §7 | **Cuando** consulta y edita un producto canónico (nombre, descripción, especificaciones, imágenes, categoría), **entonces** se persiste. |
| T-ADM-006 | I | RF-15, FLUJO-6 | **Cuando** abre la vista de coincidencias pendientes, **entonces** ve cada listado con el canónico propuesto y las características que no pudieron confirmarse. |
| T-ADM-007 | I | RF-15 | **Cuando** aprueba / rechaza / reasigna una coincidencia, **entonces** se aplica T-MAT-007/008/009 y queda auditado (usuario, fecha). |
| T-ADM-008 | I | RF-15, FLUJO-6 | **Cuando** consulta ofertas recopiladas, **entonces** puede filtrar por tienda, producto y estado de coincidencia. |
| T-ADM-009 | I | RF-16, FLUJO-6 | **Cuando** consulta ejecuciones de extracción, **entonces** ve por ejecución: tienda, inicio, fin, estado (éxito / parcial / fallo / omitida), listados procesados y errores. |
| T-ADM-010 | I | RF-16, RNF-06 | **Cuando** consulta errores relevantes, **entonces** cada error muestra módulo, operación, tienda, fecha y mensaje. |
| T-ADM-011 | I | Seguridad | **Entonces** ninguna vista administrativa expone secretos de configuración (se muestran enmascarados o no se muestran). |
| T-ADM-012 | I | UI §7 | **Entonces** no hay acción de borrado físico de tiendas/categorías en la UI administrativa; solo desactivar. *(Borrado físico de productos: definir.)* |
