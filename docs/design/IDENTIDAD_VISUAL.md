# Identidad visual v1 — mascota y logotipo

Base: `docs/requirements/VISUAL_BRIEF_MASCOT.md`, `docs/tdd/08_ACEPTACION_IDENTIDAD_VISUAL.md`, `DESIGN.md §7`.
Archivos: `frontend/public/marca/`.

| Entregable (brief) | Archivo |
|---|---|
| 1. Mascota a color | `topo-color.svg` |
| 2. Mascota monocromática | `topo-mono.svg` |
| 3. Logotipo horizontal | `logo-horizontal.svg` (transparente) |
| 4. Versión compacta | `logo-compacto.svg` (encabezado ≤ 600 px) |
| 5. Icono / favicón | `favicon.svg`, `favicon-16.png`, `favicon-32.png`, `apple-touch-icon.png` (180), `icono-512.png` |
| 6. Fondo claro y transparente | `logo-horizontal-fondo-claro.svg` + las versiones transparentes |

## Verificado automáticamente (`frontend/tests/unit/fase5`)
T-VIS-020…025 (existen, SVG con título, sin degradados/filtros/imágenes, solo paleta cálida, mono de un color,
lentes y lupa presentes, texto DealMatch, PNG con alfa) y T-VIS-030…033 (logo con alt, compacto en móvil,
favicón declarado, contraste del texto ≥ 4.5:1).

## Pendiente de revisión humana (no se puede automatizar)
| ID | Criterio | Estado |
|---|---|---|
| T-VIS-001 | 5 personas sin contexto lo reconocen como topo (≥ 4) | Pendiente |
| T-VIS-004 | Amable y profesional, no infantil en exceso | Pendiente |
| T-VIS-005 | Silueta reconocible a 16 y 32 px | Pendiente (revisar `favicon-16.png`) |
| T-VIS-006/007 | Línea limpia, color plano, sin 3D | Cumple por construcción; confirmar |
| T-VIS-008 | No copia personajes ni la imagen de referencia | Dibujo original; confirmar |

La tipografía del texto del logotipo es Literata con respaldo Georgia; para una versión definitiva conviene
convertir el texto a trazos (DS-02).
