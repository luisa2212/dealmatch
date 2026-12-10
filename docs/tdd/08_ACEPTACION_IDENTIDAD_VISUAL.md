# 08 — Aceptación de identidad visual (mascota y logotipo)

> Base: VISUAL_BRIEF_MASCOT.md. La mayoría de estos criterios son de **revisión humana (M)**; los que pueden automatizarse se marcan **A**.
> TDD aplicado al diseño: estos criterios se fijan **antes** de producir la ilustración y cada entregable debe pasarlos.

---

## 1. Criterios de aceptación de la mascota — T-VIS

| ID | Tipo | Traza | Criterio (pasa / no pasa) |
|---|---|---|---|
| T-VIS-001 | M | VIS Criterios | Se reconoce claramente como **topo** (prueba: 5 personas sin contexto lo identifican; ≥4 aciertos — *propuesta de umbral*). |
| T-VIS-002 | M | VIS Diseño | Los **lentes grandes y redondos** son visibles en todas las versiones. |
| T-VIS-003 | M | VIS Diseño | La **lupa** es identificable e integrada de forma natural (en mano o junto al personaje). |
| T-VIS-004 | M | VIS Diseño | Expresión amable, curiosa, inteligente y acogedora; **amigable y profesional, no infantil en exceso**. |
| T-VIS-005 | M | VIS Criterios | Se distingue a tamaño pequeño: favicón 16×16 y 32×32 mantiene la silueta reconocible. |
| T-VIS-006 | M | VIS Dirección | Estilo: línea a mano limpia, contorno visible no pesado, colores cálidos planos o con sombreado mínimo, textura mínima. |
| T-VIS-007 | M | VIS Dirección | **Excluye**: acabado fotográfico, 3D, exceso de pelo/detalle, acuarela compleja. |
| T-VIS-008 | M | VIS Referencias | No copia personajes, rasgos distintivos, vestuario ni estilo exacto de Tintín, Paddington, Moomin u otra franquicia; la imagen de referencia de la usuaria no se calca. |
| T-VIS-009 | M | VIS Referencia | Paleta cálida marrón/beige coherente con la referencia. |
| T-VIS-010 | M | VIS Criterios | El nombre **DealMatch** se lee con claridad en la versión principal del logotipo. |

## 2. Entregables — checklist

| ID | Tipo | Entregable (VIS "Entregables visuales futuros") | Pasa si |
|---|---|---|---|
| T-VIS-020 | M | 1. Mascota principal a color | Cumple T-VIS-001…009 |
| T-VIS-021 | M | 2. Mascota monocromática | Reconocible sin color (T-VIS-001…003) |
| T-VIS-022 | M | 3. Logotipo horizontal (mascota + DealMatch) | Cumple T-VIS-010 |
| T-VIS-023 | M | 4. Versión compacta | Reconocible y legible a tamaño reducido |
| T-VIS-024 | M | 5. Icono/favicón con la cara del topo | Cumple T-VIS-005 |
| T-VIS-025 | A | 6. Variantes sobre fondo claro y transparente | Existen ambas; la transparente tiene canal alfa real |

## 3. Integración en la aplicación (automatizable)

| ID | Tipo | Traza | Dado / Cuando / Entonces |
|---|---|---|---|
| T-VIS-030 | A | UI §2 | **Entonces** el encabezado usa el logotipo horizontal con texto alternativo "DealMatch". |
| T-VIS-031 | A | VIS entregable 5 | **Entonces** el sitio declara favicón (formatos y tamaños estándar) y el archivo existe. |
| T-VIS-032 | A | RNF-01 | **Dado** móvil, **entonces** el encabezado usa la versión compacta sin desbordar. |
| T-VIS-033 | A | UI §10 | **Entonces** el logotipo se ve correctamente sobre el fondo claro del tema (contraste suficiente). |
