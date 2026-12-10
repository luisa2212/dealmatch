# 06 — Tests E2E de flujos de usuario

> Base: USER_FLOWS.md §1–§7. Nivel **E**. Entorno: stack completo en Docker Compose con BD sembrada con los fixtures de `00_TDD_PLAN_MAESTRO.md §5`, **sin red externa** (tiendas simuladas). Cada flujo se ejecuta en escritorio y móvil.

---

### T-E2E-001 — Buscar un producto (FLUJO-1; RF-01, RF-03, RF-04, RF-05)
1. **Dado** que el usuario abre Inicio.
2. **Cuando** escribe "teléfono" en el buscador y confirma.
3. **Entonces** ve tarjetas con imagen, nombre y precio; P1 aparece con 779.00 USD como precio mínimo comparable.
4. **Cuando** pulsa la tarjeta de P1, **entonces** llega al detalle de P1.

### T-E2E-002 — Búsqueda sin resultados (FLUJO-1; CA)
**Dado** Inicio, **cuando** busca "zzzzinexistente", **entonces** ve un estado vacío comprensible en español con sugerencia de explorar categorías.

### T-E2E-003 — Explorar por categoría (FLUJO-2; RF-02)
**Dado** Inicio, **cuando** selecciona "Electrodomésticos", **entonces** ve P3 y no P1; **cuando** abre P3, **entonces** ve sus ofertas.

### T-E2E-004 — Comparar un producto (FLUJO-3; RF-06…RF-09, RF-18, RN-3, RN-5, RN-8)
**Dado** el detalle de P1:
- **Entonces** ve imagen, descripción y especificaciones.
- **Entonces** ve ofertas de Tienda A y Tienda B (no C pendiente ni D inactiva).
- **Entonces** cada oferta muestra tienda, precio, disponibilidad conocida y fecha de última consulta.
- **Entonces** la oferta de Tienda B tiene "Mejor precio"; la de A sigue visible.
- **Entonces** la oferta de B muestra "Disponibilidad no confirmada" (no "Agotado").
- En escritorio la comparativa está al lado; en móvil, debajo.

### T-E2E-005 — Visitar tienda externa (FLUJO-3 paso 6; RF-09, RN-6)
**Dado** el detalle de P1, **cuando** pulsa "Visitar tienda" en Tienda B, **entonces** se abre una pestaña nueva con la URL externa de B (interceptada en el test, sin red real).

### T-E2E-006 — Consultar historial (FLUJO-4; RF-11, UI §6)
**Dado** el detalle de P1 con historial sembrado en A y B, **cuando** accede a la sección Historial, **entonces** ve registros con fechas y valores, identificados por tienda, ordenados en el tiempo, sin rellenar huecos.

### T-E2E-007 — Gestionar favoritos (FLUJO-5; RF-12)
1. **Dado** una tarjeta de P1, **cuando** la marca como favorito, **entonces** el icono cambia.
2. **Cuando** recarga y abre Favoritos, **entonces** P1 está en la lista.
3. **Cuando** lo desmarca desde el detalle, **entonces** desaparece de Favoritos.
4. **Dado** un contexto de navegador nuevo (otro "dispositivo"), **entonces** Favoritos está vacío (limitación documentada, no se sincroniza).

### T-E2E-008 — Favorito de producto desactivado (UI §5)
**Dado** P1 en favoritos, **cuando** el admin desactiva P1 y el usuario abre Favoritos, **entonces** ve el estado "ya no disponible" y puede quitarlo; la página no falla.

### T-E2E-009 — Flujo administrativo completo (FLUJO-6; RF-13…RF-16)
**Dado** un admin autorizado (identidad simulada):
1. Crea "Tienda F" y la edita; la desactiva → no aparece en comparaciones.
2. Crea la categoría "Prueba", la desactiva → no aparece en el sitio público.
3. Abre productos y ofertas recopiladas; filtra por tienda.
4. Abre coincidencias pendientes; aprueba la de Tienda C para P1 → en el sitio público, P1 ahora muestra C (749.00) como "Mejor precio".
5. Rechaza de nuevo la coincidencia de C → B vuelve a ser "Mejor precio".
6. Consulta el estado de recopilaciones y ve la última ejecución "parcial" con el error de Tienda C (módulo, operación, tienda).

### T-E2E-010 — Acceso administrativo denegado (FLUJO-7)
**Dado** una identidad Google simulada no autorizada, **cuando** intenta entrar al panel, **entonces** ve "acceso denegado" y no puede abrir ninguna ruta administrativa.

### T-E2E-011 — Resiliencia: tienda caída durante el uso (ARQ §6; RNF-05; CA)
**Dado** que se lanza una recopilación donde Tienda C falla, **cuando** el usuario busca y abre detalles durante la ejecución, **entonces** todo responde con datos de la BD; al terminar, A y B se actualizaron.

### T-E2E-012 — Error recuperable de API (UI §8)
**Dado** que la API devuelve 503 una vez, **cuando** el usuario abre Resultados, **entonces** ve mensaje recuperable; **cuando** pulsa "Reintentar", **entonces** ve los resultados.

### T-E2E-013 — Recorrido responsive (RNF-01; UI §9)
**Para** Inicio, Resultados, Categoría, Detalle, Favoritos y Panel en 3 viewports, **entonces** no hay scroll horizontal y no hay elementos superpuestos (comprobación automática de ancho + captura para revisión visual).
