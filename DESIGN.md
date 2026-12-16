---
name: "Quote Evaluator"
description: "Folio auditable de evaluación y adjudicación de cotizaciones industriales bajo el mundo visual Folio Cartográfico (Cartographic Geological Survey Folio)."
colors:
  survey-terracotta: "#9E3818"
  survey-terracotta-deep: "#7E2A10"
  masthead-terracotta-tint: "#E28A6B"
  slate-olive-masthead: "#192823"
  masthead-border-deep: "#0F1916"
  masthead-sage-muted: "#B8C9C1"
  contour-viridian: "#0D5C48"
  ochre-umber: "#7C4A08"
  fault-carmine: "#8F1D1D"
  retired-stone-ink: "#505C56"
  stone-vellum: "#F4F3EC"
  vellum-bright: "#FAF9F4"
  marginalia-recess: "#EAE8DC"
  datum-selection: "#E3E0CF"
  duplicate-stone: "#ECEAE0"
  citation-wash: "#F4DFC8"
  focus-line-wash: "#EFCBA8"
  mineral-hairline: "#C8C5B3"
  hairline-whisper: "#DAD7C7"
  survey-ink: "#16201C"
  charcoal-olive-ink: "#303E38"
  lichen-muted: "#495851"
  audit-obsidian-green: "#151E1B"
  audit-vellum-ink: "#E7ECE9"
typography:
  verdict-display:
    fontFamily: "Manrope, system-ui, -apple-system, 'Segoe UI', sans-serif"
    fontSize: "26px"
    fontWeight: 800
    lineHeight: 1.14
    letterSpacing: "-0.03em"
  masthead-title:
    fontFamily: "Manrope, system-ui, -apple-system, 'Segoe UI', sans-serif"
    fontSize: "21px"
    fontWeight: 800
    lineHeight: 1.18
    letterSpacing: "-0.024em"
  subview-heading:
    fontFamily: "Manrope, system-ui, -apple-system, 'Segoe UI', sans-serif"
    fontSize: "19px"
    fontWeight: 800
    lineHeight: 1.25
    letterSpacing: "-0.02em"
  inspector-title:
    fontFamily: "Manrope, system-ui, -apple-system, 'Segoe UI', sans-serif"
    fontSize: "17px"
    fontWeight: 800
    lineHeight: 1.28
    letterSpacing: "-0.018em"
  section-title:
    fontFamily: "Manrope, system-ui, -apple-system, 'Segoe UI', sans-serif"
    fontSize: "16px"
    fontWeight: 800
    lineHeight: 1.3
    letterSpacing: "-0.015em"
  stat-figure:
    fontFamily: "Fira Code, ui-monospace, SFMono-Regular, Menlo, monospace"
    fontSize: "18px"
    fontWeight: 700
    lineHeight: 1.25
    fontFeature: "tnum"
  body:
    fontFamily: "Manrope, system-ui, -apple-system, 'Segoe UI', sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.5
  table-cell:
    fontFamily: "Manrope, system-ui, -apple-system, 'Segoe UI', sans-serif"
    fontSize: "13px"
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: "Manrope, system-ui, -apple-system, 'Segoe UI', sans-serif"
    fontSize: "12px"
    fontWeight: 700
    lineHeight: 1.35
  mono-data:
    fontFamily: "Fira Code, ui-monospace, SFMono-Regular, Menlo, monospace"
    fontSize: "12.5px"
    fontWeight: 500
    lineHeight: 1.55
    fontFeature: "tnum"
  table-key:
    fontFamily: "Fira Code, ui-monospace, SFMono-Regular, Menlo, monospace"
    fontSize: "11px"
    fontWeight: 500
    lineHeight: 1.4
    letterSpacing: "0.08em"
rounded:
  none: "0px"
  xs: "2px"
  full: "50%"
spacing:
  2xs: "4px"
  xs: "6px"
  sm: "8px"
  md: "12px"
  base: "14px"
  lg: "16px"
  xl: "18px"
  2xl: "24px"
  3xl: "28px"
components:
  masthead:
    backgroundColor: "{colors.slate-olive-masthead}"
    textColor: "{colors.stone-vellum}"
    padding: "11px 28px"
  view-tab:
    backgroundColor: "transparent"
    textColor: "{colors.masthead-sage-muted}"
    padding: "7px 10px"
  view-tab-active:
    backgroundColor: "transparent"
    textColor: "#FFFFFF"
    padding: "7px 10px"
  button-masthead:
    backgroundColor: "transparent"
    textColor: "{colors.stone-vellum}"
    rounded: "{rounded.xs}"
    padding: "7px 12px"
  button-primary:
    backgroundColor: "{colors.survey-terracotta}"
    textColor: "#FAF9F5"
    rounded: "{rounded.xs}"
    padding: "8px 14px"
  button-primary-hover:
    backgroundColor: "{colors.survey-terracotta-deep}"
    textColor: "#FAF9F5"
  button-secondary:
    backgroundColor: "{colors.vellum-bright}"
    textColor: "{colors.survey-ink}"
    rounded: "{rounded.xs}"
    padding: "8px 14px"
  button-secondary-hover:
    backgroundColor: "{colors.datum-selection}"
    textColor: "{colors.survey-ink}"
  text-action:
    backgroundColor: "transparent"
    textColor: "{colors.survey-terracotta}"
    padding: "4px 0"
  filter-tab:
    backgroundColor: "transparent"
    textColor: "{colors.lichen-muted}"
    padding: "6px 2px 10px"
  filter-tab-active:
    backgroundColor: "transparent"
    textColor: "{colors.survey-ink}"
    padding: "6px 2px 10px"
  inspector-tab:
    backgroundColor: "transparent"
    textColor: "{colors.lichen-muted}"
    padding: "11px 2px"
  inspector-tab-active:
    backgroundColor: "transparent"
    textColor: "{colors.survey-ink}"
    padding: "11px 2px"
  citation-link:
    backgroundColor: "transparent"
    textColor: "{colors.survey-terracotta}"
    padding: "0"
  status-mark-eligible:
    backgroundColor: "transparent"
    textColor: "{colors.contour-viridian}"
  status-mark-hold:
    backgroundColor: "transparent"
    textColor: "{colors.survey-terracotta}"
  status-mark-warn:
    backgroundColor: "transparent"
    textColor: "{colors.ochre-umber}"
  status-mark-error:
    backgroundColor: "transparent"
    textColor: "{colors.fault-carmine}"
  status-mark-duplicate:
    backgroundColor: "transparent"
    textColor: "{colors.retired-stone-ink}"
  datum-ruler:
    width: "112px"
    height: "11px"
  rule-mark:
    width: "16px"
    height: "16px"
  table-row-selected:
    backgroundColor: "{colors.datum-selection}"
    textColor: "{colors.survey-ink}"
  marginalia-folio:
    backgroundColor: "{colors.marginalia-recess}"
    textColor: "{colors.survey-ink}"
    rounded: "{rounded.none}"
    padding: "18px 24px 24px"
  field-input:
    backgroundColor: "{colors.vellum-bright}"
    textColor: "{colors.survey-ink}"
    rounded: "{rounded.xs}"
    padding: "8px 10px"
---

# Design System: Quote Evaluator

## Overview

**Creative North Star: "Folio Cartográfico (Cartographic Geological Survey Folio)"**

Quote Evaluator adopta la disciplina editorial de una carta temática topográfica y geológica (IGM / SERNAGEOMIN, candidato 6 de 7, `seed:0541af7728fd4729`) para convertir la evaluación de cotizaciones industriales en un folio continuo de dos hojas de borde a borde. Un cabezal comprometido en verde pizarra oliva oscuro (`#192823`) fija el marco normativo de la solicitud (título de RFQ, código, umbral ISO 8528-1, tipo de cambio y marca temporal UTC), mientras el área operativa se despliega sobre papel vitela mineral cálido (`#F4F3EC`) partido por un eje vertical estructural de tinta (`1.5px solid #16201C`) que une el cuadro comparativo principal a la izquierda con el folio de marginalia de evidencia (`#EAE8DC`) a la derecha.

El sistema reemplaza por completo la estética anterior («Plano Unifilar») y rechaza sin excepciones las tarjetas blancas flotantes sobre gris, las sombras proyectadas, las cajas de métricas KPI tipo dashboard SaaS y la «sopa de píldoras» de colores. Toda la jerarquía nace de la proporción tipográfica (`Manrope` + `Fira Code` autoalojadas en `./fonts/`), del sistema de filetes (`1px` mineral y `1.5px` de datum), de símbolos cartográficos sin caja y de reglas de escala calibradas por fila que registran cada oferta frente al datum común `#1` dentro de un único archivo HTML autocontenido sin backend ni bundler, apto para `file://`, Vercel, móvil e impresión firmable (`@media print`).

**Key Characteristics:**
- **Folio continuo sin tarjetas ni sombras:** Cero `box-shadow`, cero cajas flotantes y cero fondos tipo píldora en estados, filtros o citas; las regiones se articulan mediante papel vitela (`#F4F3EC`), marginalia rehundida (`#EAE8DC`), hoja clara (`#FAF9F4`) y filetes continuos de tinta (`1.5px`) o mineral (`1px`).
- **Terracota de agrimensura para acción y retención crítica:** `#9E3818` (`--terracotta`) gobierna botones primarios, enlaces de acción, subrayados de pestañas y filtros activos, el retículo direccional de fila seleccionada, las citas navegables por línea, el foco `:focus-visible` y el achurado de ahorro retenido (`#hatch-hold`).
- **Reglas de escala calibradas sobre el datum `#1`:** Cada fila del cuadro comparativo incorpora un SVG inline (`112×11px`, `_datum_scale_svg`) alineado al mismo eje vertical `#1` (`1.5px solid #16201C`), reservando la saturación y el achurado diagonal de 45° (`#hatch-hold`) exclusivamente para la varianza económica frente a la oferta líder.
- **Símbolos cartográficos sin caja y tira posicional de 4 marcas:** Los dictámenes se representan con símbolos topográficos inline de `15×15px` (hito, estación triangular, círculo partido, aspa, paralelas punteadas) más etiqueta en español, y la columna `Reglas` alinea 4 ranuras fijas `D·C·M·P` de `16×16px` sin contenedores de fondo.
- **Tipografía autoalojada offline-first con bloqueo tabular:** `Manrope` (`400`–`800`) y `Fira Code` (`400`–`700`, `tabular-nums`) se cargan desde archivos WOFF2 locales en `./fonts/` (sin CDN externo), aislando prosa y cifras con precisión auditable.

## Colors

Paleta mineral de papel de archivo y tintas cartográficas de alto contraste (todos los pares texto/fondo verificados entre `5.22:1` y `15.01:1` bajo WCAG 2.1 AA), diseñada para operar sin fondos de píldora y concentrar la saturación únicamente en interacción y varianza normativa.

### Primary
- **Survey Terracotta** (`#9E3818`, `--terracotta` y `--hold`): Tinta principal de interacción y retención técnica ISO 8528-1. Se aplica en botones primarios (`.btn.primary`), acciones textuales subrayadas (`.text-action`), coordenadas de cita navegables (`.cite-btn`), subrayado de filtro y pestaña activa del inspector (`2.5px`), retículo y título de fila seleccionada (`.reticle-ico`, `.cmp-row.selected .offer-btn`), flecha activa de ordenamiento (`.sort-ico`), `accent-color` de gobernanza, `caret-color`, `:focus-visible`, punto de línea citada (`.ln-dot`), dictamen `En aclaración técnica` (`Aclarar kW`) y achurado `#hatch-hold`. Contraste `6.22:1` sobre `#F4F3EC`, `5.63:1` sobre `#EAE8DC`, `5.22:1` sobre `#E3E0CF` y `6.57:1` con texto `#FAF9F5` sobre fondo `#9E3818`.
- **Survey Terracotta Deep** (`#7E2A10`, `--terracotta-hover`): Estado hover de `.btn.primary`, `.text-action`, `.cite-btn` y enlaces en pie de página (`8.48:1` sobre `#F4F3EC`).
- **Masthead Terracotta Tint** (`#E28A6B`): Versión luminosa sobre superficie oscura para el emblema cartográfico SVG `.brand-mark` y el subrayado de `2px` de la pestaña de vista activa (`.view-tab[aria-selected="true"]`) dentro del cabezal `#192823` (`5.90:1`).

### Secondary
- **Slate Olive Masthead** (`#192823`, `--masthead`): Fondo estructural del cabezal superior fijo (`.masthead`) y base del favicon SVG inline (`#D97757` en la cruz del retículo del favicon). Contraste `13.79:1` con `#F4F3EC`.
- **Masthead Border Deep** (`#0F1916`): Filete estructural inferior de `2px` que remata `.masthead` contra el folio de vitela.
- **Masthead Sage Muted** (`#B8C9C1`, `--masthead-muted`): Código de RFQ (`.rfq-id`), metadatos de cabecera (`.meta-line`) y pestañas de vista inactivas (`.view-tab`) sobre `#192823` (`8.88:1`). Los botones `.hdr-btn` sobre el cabezal usan borde `rgba(184, 201, 193, 0.38)` y hover en `rgba(244, 243, 236, 0.1)`.

### Tertiary
- **Contour Viridian** (`#0D5C48`, `--ok`): Oferta adjudicable hoy (`Elegible`), reglas aprobadas (`Cumple`), diferencial base (`Base #1`) y barra sólida de referencia en `_datum_scale_svg`. Contraste `7.15:1` sobre `#F4F3EC` y `5.99:1` sobre `#E3E0CF`.
- **Ochre Umber** (`#7C4A08`, `--warn`): Ofertas observadas por datos faltantes (`Observada · faltan datos` / `Falta dato`), alertas de regla (`Alerta`), contador de acciones HITL pendientes (`#kpi-pending-count`), tramo de sobreprecio en la regla de escala para ofertas observadas y franja de advertencias `.warn-band`. Contraste `6.65:1` sobre `#F4F3EC` y `5.72:1` sobre `#F4DFC8`.
- **Fault Carmine** (`#8F1D1D`, `--err`): Reservado estrictamente para ofertas rechazadas bajo especificación (`Bajo mínimo`), bloqueadas por error (`Bloqueada`) y reglas fallidas (`Falla`). Contraste `7.99:1` sobre `#F4F3EC`.
- **Retired Stone Ink** (`#505C56`, `--dup`): Tinta neutra de ofertas descartadas por duplicado exacto `SHA-256` (`Duplicado`) y sus filas retiradas `.cmp-row.is-dup`. Contraste `5.79:1` sobre `#ECEAE0`.

### Neutral
- **Stone Vellum** (`#F4F3EC`, `--vellum` y `--masthead-fg`): Lienzo principal del folio, fondo de `body`, encabezados de tabla, hojas del cuadro comparativo y tinta clara sobre el cabezal oscuro.
- **Vellum Bright** (`#FAF9F4`, `--vellum-bright`): Papel claro para el visor literal de documentos fuente (`.src-box`, `.src-sheet`), vista previa de correo HITL (`.mail-subj`, `.mail-body`), campos editables (`.field-input`, `.search-input`, borde `#B5B19C`), botones secundarios (`.btn`), notas normativas (`.norm-note`, `.hitl-notice`), caption de tabla, franja colapsable `.method-band` y estado hover de filas comparativas (`.cmp-row:hover`).
- **Marginalia Recess** (`#EAE8DC`, `--marginalia`): Superficie rehundida sin margen para el folio derecho del Inspector de evidencia (`.inspector-folio`), la columna derecha de magnitudes ejecutivas (`.marginalia-stats`) y las cabeceras de documentos fuente (`.src-head`).
- **Datum Selection** (`#E3E0CF`, `--selection`): Lavado plano de selección activa para la fila comparativa enfocada (`.cmp-row.selected`, con filete inferior `#A8A48E`), banda móvil seleccionada (`.m-band.selected`) y hover de botones secundarios (`.btn:hover`).
- **Duplicate Stone** (`#ECEAE0`, `--dup-wash`): Fondo desaturado de filas y bandas móviles marcadas como duplicado `SHA-256` (`.is-dup`); al seleccionarse para auditoría, recupera `--selection` (`#E3E0CF`) y tinta `--ink` / `--terracotta`.
- **Citation Wash & Focus Line Wash** (`#F4DFC8` `--cite-wash` / `#EFCBA8` `--focus-wash`): Lavados cálidos de resaltado en el visor de documentos fuente para líneas citadas (`.src-line.cited`, `12.91:1` con `#16201C`) y línea enfocada activa (`.src-line.focused`, `10.96:1` con `#16201C`). `--cite-wash` también respalda `.warn-band` y la guarda de corchetes HITL (`.draft-guard`, borde `#D9A784`, texto `#7A270D`, `7.65:1`). La selección de texto (`::selection`) usa `#E5C8B3` sobre `#16201C`.
- **Mineral Hairline & Hairline Whisper** (`#C8C5B3` `--hairline` / `#DAD7C7` `--hairline-soft`): Filetes continuos de `1px` para bordes exteriores del folio (`.folio-sheet`), filas de tabla, filas de gobernanza, ítems de reglas y citas, bordes de `.src-sheet` y divisores suaves entre líneas de texto fuente. Los trazos auxiliares de la regla de escala SVG y del scrollbar (`html`) emplean tonos piedra afines (`#CFCBB8`, `#C2BEA9`, `#B8B4A0`, `#9E9A87`, `#9A9784`, `#96927E`, `#6B756E`, `#525E58`).
- **Survey Ink** (`#16201C`, `--ink` y `--datum-rule`): Tinta principal de títulos, cifras fuertes, botones secundarios y filetes estructurales de `1.5px` (eje central de `.split-folio`, separador de `.exec-band`, `.gov-band`, `.subview-bar`, `footer` y eje vertical `#1` en `_datum_scale_svg`). Contraste `15.01:1` sobre `#F4F3EC`.
- **Charcoal Olive Ink** (`#303E38`, `--ink-2`): Texto narrativo secundario (`.verdict-summary`, `.gov-main`, `.rule-detail`, `.cite-excerpt`, `.norm-note`, `.method-list`) y encabezados de columna `th` (`10.09:1` sobre `#F4F3EC`).
- **Lichen Muted** (`#495851`, `--muted`): Subetiquetas, captions, filtros y pestañas inactivas, números de línea no citados, rangos no activos y pie de página (`6.75:1` sobre `#F4F3EC`, `6.10:1` sobre `#EAE8DC`, `5.66:1` sobre `#E3E0CF`).
- **Audit Obsidian Green & Vellum Ink** (`#151E1B` / `#E7ECE9`): Fondo oscuro dedicado exclusivamente al visor de registro inmutable `audit_log.json` (`.json-pre`, `14.25:1`, con `color-scheme: dark` y pulgar de scrollbar `#4A5D55`).

### Named Rules
**The Zero-Pill Ink Rule.** Los dictámenes de cotización, las marcas de regla, los filtros de tabla y las coordenadas de cita nunca llevan contenedores rellenos ni píldoras de color (`background: transparent`). Toda diferenciación semántica se comunica directamente mediante tinta WCAG 2.1 AA sobre papel vitela o marginalia, acompañada siempre de un símbolo SVG topográfico o marca posicional y etiqueta en español.

**The Single-Datum Saturation Rule.** En la columna `Escala vs #1`, el campo en reposo permanece neutro en piedra y grafito (`#CFCBB8`, `#9E9A87`, `#6B756E`), registrado contra el eje vertical común de la oferta líder (`1.5px solid #16201C`). La saturación cromática (`#0D5C48`, `#7C4A08`, `#9E3818` y el patrón achurado diagonal `#hatch-hold`) se reserva estrictamente para la oferta base y el tramo diferencial que exige decisión o aclaración.

**The Single-Reticle Focal Rule.** Al seleccionar una fila comparativa, la hoja no añade barras laterales ni elevación: aplica el lavado plano `#E3E0CF` (`--selection`), revela el retículo direccional terracota `.reticle-ico` (`12×12px`, desplazamiento de `-4px` a `0`) y tiñe únicamente el nombre accionable `.offer-btn` en `#9E3818`, manteniendo sereno el resto del cuadro.

## Typography

**Display / Body / Mono Fonts:** `Manrope` (fuente variable WOFF2 autoalojada en `./fonts/manrope-latin.woff2` y `./fonts/manrope-latin-ext.woff2`, pesos `400 800`, `font-display: swap`; respaldo `system-ui, -apple-system, 'Segoe UI', sans-serif`) sostiene tanto los titulares editoriales pesados (`800`, tracking ajustado negativo) como la lectura operativa densa en español sin depender de servidores externos. `Fira Code` (WOFF2 autoalojada en `./fonts/fira-code-latin.woff2` y `./fonts/fira-code-latin-ext.woff2`, pesos `400 700`, `font-display: swap`; respaldo `ui-monospace, SFMono-Regular, Menlo, monospace`) bloquea estrictamente cifras financieras, potencias, tasas FX, códigos de regla, coordenadas `:L#`, hashes `SHA-256` y documentos fuente con `font-variant-numeric: tabular-nums`.

### Hierarchy
- **Verdict Display** (`Manrope`, `800`, `26px` en escritorio / `20px` en `<=768px`, line-height `1.14`, tracking `-0.03em`, `text-wrap: balance`): Titular ejecutivo del dictamen adjudicable hoy (`.verdict-head h2`).
- **Masthead Title** (`Manrope`, `800`, `21px` en escritorio / `18px` en `<=768px`, line-height `1.18`, tracking `-0.024em`, `text-wrap: balance`): Título principal de la licitación (`h1`) dentro de `.masthead`.
- **Subview Heading** (`Manrope`, `800`, `19px`, line-height `1.25`, tracking `-0.02em`): Encabezados de vistas secundarias (`.subview-bar h2` en `Fuentes` y `Audit JSON`).
- **Inspector Title** (`Manrope`, `800`, `17px`, line-height `1.28`, tracking `-0.018em`): Identificación de oferta y proveedor en la cabecera del folio de marginalia (`.insp-title-row h2`).
- **Section Title** (`Manrope`, `800`, `16px`, line-height `1.3`, tracking `-0.015em`): Títulos de módulos del folio izquierdo (`.section-title` y `.gov-head h2`).
- **Stat Figure** (`Fira Code`, `700`, `18px` en escritorio / `16px` en `<=768px`, line-height `1.25`, `tabular-nums`): Magnitudes en `.marginalia-stats` (`.stat-fig`), emparejadas con unidades en prosa `.stat-unit` en `Manrope` (`13px`, peso `600`, `--muted`, p. ej. `de 4` o `pendientes`).
- **Body & Executive Narrative** (`Manrope`, `400`, `14px`, line-height `1.5` en `body` y `1.6` en `.verdict-summary`; `13.5px` con line-height `1.58` en `.rationale-copy` y peso `800` en `.offer-btn` / `.insp-section-hd`): Prosa con medida controlada (`max-width: 68ch` en resumen ejecutivo, gobernanza y notas metodológicas; `66ch` en `.mail-body`; `64ch` en racional y notas normativas; `60ch` en `.rule-detail`).
- **Table Cell & UI Controls** (`Manrope`, `400`–`700`, `13px`, line-height `1.5`; `12.5px` peso `600`–`700` en `.view-tab`, `.hdr-btn`, `.btn`, `.text-action`, `.st-mark`, `.rule-item-head`, `.cite-item`): Celdas comparativas, gobernanza, pestañas, botones e inputs.
- **Label & Micro-Metadata** (`Manrope`, `600`–`700`, `12px`, line-height `1.35`): Encabezados `th`, captions, `.meta-line`, `.cell-sub`, `.stat-sub`, `.gov-meta`, `.field-lbl`, `.m-lbl` y `footer`.
- **Mono Data & Audit Code** (`Fira Code`, `500`–`700`, `12.5px`, line-height `1.55`–`1.58`, `tabular-nums`; `12px` en `.rfq-id`, `.cite-btn`, `.gov-code`, `11.5px` en `.rule-code`, `13px` `700` en `.file-title`): Líneas de documento fuente (`.src-box`, `.src-body`), registro `audit_log.json` (`.json-pre`), citas `:L#`, códigos de regla y huellas `SHA-256`.
- **Table Key** (`Fira Code`, `500`, `11px`, line-height `1.4`, tracking `0.08em`, `--muted`): Leyenda `.th-sub` (`D·C·M·P`) bajo el encabezado de `Reglas`.

### Named Rules
**The Self-Hosted Tabular Lock Rule.** Ninguna cifra de negocio, potencia, tasa cambiaria, código de regla ni número de línea depende de tipografía de sistema variable ni de Google Fonts en línea: todo dato cuantitativo y de auditoría se bloquea en `Fira Code` autoalojada (`./fonts/fira-code-*.woff2`, `font-variant-numeric: tabular-nums`) con alineación derecha (`.r`) en columnas numéricas, mientras los rótulos y unidades en prosa (`.stat-unit`, `.cell-sub`) permanecen en `Manrope` (`./fonts/manrope-*.woff2`).

## Layout

Hoja continua centrada `.folio-sheet` de ancho máximo `1480px` (`margin: 0 auto`, enmarcada por filetes laterales `1px solid #C8C5B3`), sin márgenes vacíos ni tarjetas separadas entre secciones. La barra superior `.masthead` (`position: sticky; top: 0; z-index: 30; border-bottom: 2px solid #0F1916`) mide su propia altura en tiempo real mediante `syncMastheadOffset()` para mantener sincronizada `--masthead-h` (`72px` por defecto) y anclar el inspector pegajoso sin solapamientos. Tanto `html` (`scrollbar-color: #9A9784 #F4F3EC`) como `.json-pre` (`scrollbar-color: #4A5D55 #151E1B`) emplean `scrollbar-width: thin`.

- **Franja ejecutiva de dos zonas (`.exec-band`):** Rejilla full-bleed `minmax(0, 1.58fr) minmax(380px, 1fr)` (~61% / 39%) rematada por `border-bottom: 1.5px solid #16201C`. A la izquierda, `.verdict-zone` (`padding: 22px 28px`, `gap: 12px`) expone el titular de adjudicación, el símbolo de dictamen, el resumen de trade-off económico (`max-width: 68ch`) y los dos enlaces de acción (`.verdict-actions`, `gap: 18px`). A la derecha, `.marginalia-stats` (`background: #EAE8DC; border-left: 1.5px solid #16201C`) apila exactamente 3 filas horizontales planas (`.stat-row`, `padding: 13px 24px`, separadas por `1px solid #C8C5B3`), sin cajas KPI individuales.
- **Espacio de trabajo de folio dividido (`.split-folio`):** Rejilla sin brecha (`gap: 0`) `minmax(0, 1.58fr) minmax(380px, 1fr)` con `align-items: stretch`, dividida verticalmente por el eje central `border-left: 1.5px solid #16201C` de `.inspector-folio`:
  - **Hoja izquierda (`.ledger-sheet`):** Encadena la barra de filtros (`.ledger-bar`, `padding: 14px 28px 0`), la tabla comparativa de 6 columnas (`.cmp-table`: `Oferta`, `Dictamen`, `Potencia`, `Precio USD`, `Escala vs #1 · Plazo`, `Reglas D·C·M·P`), la cola plana de aprobación humana (`.gov-band`, `padding: 20px 28px`, `border-top: 1.5px solid #16201C`) y los criterios normativos colapsables (`.method-band`, `padding: 13px 28px`, `border-top: 1px solid #C8C5B3`).
  - **Hoja derecha de marginalia (`.inspector-folio`):** Fondo `#EAE8DC`, contiene `.insp-sticky` (`position: sticky; top: var(--masthead-h, 72px)`), cabecera `.insp-head` (`padding: 18px 24px 14px`), pestañas subrayadas `.insp-tabs` (`padding: 0 24px`, `gap: 16px`, `border-bottom: 1px solid #16201C`) y cuerpo `.insp-body` (`padding: 18px 24px 24px`, `gap: 16px`).
- **Vistas secundarias de borde a borde (`Fuentes` y `Audit JSON`):** Cabecera `.subview-bar` (`padding: 18px 28px`, `border-bottom: 1.5px solid #16201C`), rejilla `.src-grid` de 2 columnas simétricas (`repeat(2, minmax(0, 1fr))`) sin brecha separadas por filetes `#C8C5B3`, y visor `.json-pre` (`padding: 20px 28px`, `max-height: 660px`).
- **Pie de página (`footer`):** `max-width: 1480px`, `padding: 16px 28px 34px`, `border-top: 1.5px solid #16201C`; aloja de forma discreta la versión del motor y, en modo demo, el aviso de caso ficticio más los enlaces a GitHub y `docs/DECISIONES.md`.
- **Ritmo de espaciado:** Escala observada de `4px` (`2xs`), `6px` (`xs`), `8px` (`sm`), `12px` (`md`), `14px` (`base`), `16px` (`lg`), `18px` (`xl`), `24px` (`2xl`) y `28px` (`3xl`, sangría lateral canónica del folio en escritorio).
- **Breakpoints y medios adaptativos:**
  - `<=1140px` (escritorio compacto / tablet): `.exec-band` y `.split-folio` colapsan a `1fr`; `.marginalia-stats` cambia su eje a `border-top: 1px solid #16201C`; `.inspector-folio` pasa a cajón de pantalla completa (`position: fixed; inset: 0; z-index: 50; overflow-y: auto; display: none`, visible con `.drawer-open`), desactiva `sticky` en `.insp-sticky` y muestra `.insp-back` con cierre por botón o tecla `Escape` y restauración de foco al disparador.
  - `<=768px` (móvil): `.masthead` pasa a `position: static`; `.folio-sheet` retira los bordes laterales; `.view-tabs` pasa a rejilla de 3 columnas iguales y `.hdr-actions` a 2 columnas; `.table-wrap` se oculta y muestra `.mobile-bands` (bandas continuas de borde a borde con cuadrícula `2×2`); `.filter-tabs` habilita desplazamiento horizontal sin scrollbar visible; `.gov-row`, `.cite-item`, `.src-grid` y `.draft-fields` colapsan a `1fr`; sangrías laterales pasan a `16px`.
  - `@media (pointer: coarse)`: Todos los controles accionables (`.hdr-btn`, `.flt-btn`, `.btn`, `.cite-btn`, `.text-action`, `.insp-tab`, `.view-tab`) garantizan altura táctil mínima de `44px`.
  - `@media (prefers-reduced-motion: reduce)`: Desactiva `scroll-behavior` y anula toda transición y animación (`transition: none !important; animation: none !important`).
  - `@media print`: Genera un acta monocroma (`10.5pt`, `#000000` sobre `#FFFFFF`, cabezal con `border-bottom: 2px solid #000000`), oculta navegación, botones, filtros e inspector interactivo, fuerza la tabla completa visible y revela `.print-only` con el anexo íntegro de trazabilidad (`.print-offer` con `break-inside: avoid`).

## Elevation & Depth

El sistema opera sobre una profundidad estrictamente plana y arquitectónica: no existen sombras proyectadas (`box-shadow: none` en toda la interfaz), ni superficies flotantes, ni desenfoques de vidrio. La jerarquía espacial emerge de cuatro valores tonales de papel mineral (`#F4F3EC` vitela principal → `#EAE8DC` marginalia rehundida → `#FAF9F4` hoja brillante de evidencia/inputs → `#E3E0CF` lavado de selección activa) articulados por dos grosores normativos de filete (`1px` para divisiones internas y `1.5px` para ejes estructurales de datum, más `2px` bajo el cabezal oscuro).

**Shadow Vocabulary:**
- `elevation-none`: `none` — Ausencia intencional y absoluta de `box-shadow` en toda la hoja, incluidos botones, tabla, bandas móviles, inspector y cajón compacto.

**Stacking Contexts:**
- Cabezal superior fijo (`.masthead`): `z-index: 30`.
- Folio de evidencia en modo cajón compacto (`<=1140px`, `.inspector-folio.drawer-open`): `z-index: 50`.

### Named Rules
**The Flat Folio Rule.** Ningún contenedor, fila, botón ni inspector puede usar `box-shadow`, tarjetas flotantes con margen exterior ni gradientes decorativos. Toda separación de zonas se resuelve mediante cambio tonal de papel (`#F4F3EC` vs `#EAE8DC` vs `#FAF9F4`) y filetes continuos de `1px` (`#C8C5B3` / `#DAD7C7`) o `1.5px` (`#16201C`).

## Shapes

Geometría de carta impresa y regla de dibujo técnico: aristas rectas en planos y tablas, radios mínimos de precisión en controles interactivos y trazos SVG uniformes sin relleno de contenedor.

- **Sin radio (`0px`, `none`):** `.folio-sheet`, `.exec-band`, `.marginalia-stats`, `.inspector-folio`, `.cmp-table`, `.m-band`, `.src-sheet`, `.src-box`, `.norm-note`, `.hitl-notice`, `.draft-guard`, `.mail-subj`, `.mail-body` y `.json-pre`.
- **Radio micro mecanizado (`2px`, `xs`):** Reservado estrictamente para controles rectangulares interactivos: `.btn`, `.btn.primary`, `.hdr-btn`, `.field-input` y `.search-input`.
- **Círculo completo (`50%`, `full`):** Uso exclusivo en `.ln-dot` (`5×5px` en `#9E3818`), el punto que acompaña el número de línea citada o enfocada en el visor de documentos fuente.
- **Gramática de filetes y subrayados:** `2px solid #0F1916` bajo `.masthead`; `1.5px solid #16201C` en el eje vertical de `.split-folio` / `.marginalia-stats` y separadores mayores (`.exec-band`, `.gov-band`, `.subview-bar`, `footer`, `.m-band`); `1px solid #16201C` bajo `.ledger-bar`, `thead th` e `.insp-tabs`; `1px solid #C8C5B3` en filas de datos; subrayado activo de `2.5px solid #9E3818` en `.flt-btn[aria-pressed="true"]` e `.insp-tab[aria-selected="true"]`, y de `2px solid #E28A6B` en `.view-tab[aria-selected="true"]`.
- **Iconografía SVG cartográfica y patrón achurado (`#hatch-hold`):** Todos los iconos se renderizan como SVGs inline (cero glifos Unicode en controles): emblema reticular `.brand-mark` (`24×24`, `1.7px`), símbolos topográficos de dictamen `_svg_survey_symbol` (`15×15`, `1.6px` — `benchmark`, `station`, `partial`, `cross`, `parallel`), marcas de regla `_svg_mark` (`13×13`, `1.8px` — `check`, `alert`, `pause`, `cross`, y guion `skip` `1.5px` en `#96927E`), acciones de cabecera y chevron (`14×14`, `1.5px`–`1.7px`), flechas direccionales (`13×13`, `1.65px`), flecha diagonal de cita y retículo de fila (`12×12`, `1.65px`–`1.7px`), flechas de ordenamiento (`11×11`, `1.5px`) y patrón SVG `<pattern id="hatch-hold">` (`5×5`, rotación `45°`, línea `1.35px` en `#9E3818`) para ahorro potencial retenido.

## Components

Todos los controles interactivos comparten `:focus-visible { outline: 2px solid #9E3818; outline-offset: 2px; }` y transiciones medidas con `--ease-out: cubic-bezier(0.22, 1, 0.36, 1)` (`0.14s`–`0.18s`), anuladas automáticamente bajo `prefers-reduced-motion: reduce`.

### Committed Slate-Olive Masthead & View Switcher (`.masthead`, `.view-tabs`, `.hdr-btn`)
Cabezal institucional fijo en `#192823` con filete inferior `2px solid #0F1916` que ancla la licitación, la navegación de vistas y las exportaciones globales.
- **Anatomía y relleno:** `.masthead-inner` (`max-width: 1480px`, `padding: 11px 28px`, `gap: 18px`), emblema reticular `.brand-mark` (`24×24`, `#E28A6B`), `h1` (`21px` Manrope `800`, `#F4F3EC`), código `.rfq-id` (`12px` Fira Code `500`, `#B8C9C1`) y `.meta-line` (`12px`, `#B8C9C1` con valores en `<strong>` `#F4F3EC`).
- **View Switcher (WAI-ARIA `tablist`):** `.view-tabs` sin fondo ni caja (`gap: 4px`). Pestañas `.view-tab` (`padding: 7px 10px`, `12.5px` `600`, `#B8C9C1`, `border-bottom: 2px solid transparent`); hover `#FFFFFF`; activa `[aria-selected="true"]` en `#FFFFFF` con `border-bottom-color: #E28A6B`. Soporta flechas, `Home`/`End` y atajos de teclado `1` (`Evaluación`), `2` (`Fuentes`) y `3` (`Audit JSON`).
- **Acciones globales (`.hdr-btn`):** `padding: 7px 12px`, radio `2px`, borde `1px solid rgba(184,201,193,.38)`, fondo `transparent`, texto `#F4F3EC`, icono SVG `14×14`; hover en `rgba(244,243,236,.1)` con borde `#F4F3EC`.

### Executive Decision Band & Marginalia Figures Ledger (`.exec-band`, `.verdict-zone`, `.marginalia-stats`)
Cabecera de dictamen full-bleed (`61/39`) sin cajas de KPI ni métricas de telemetría.
- **Verdict Zone (`.verdict-zone`):** Sobre `#F4F3EC` (`padding: 22px 28px`, `gap: 12px`), combina `h2` (`26px` `800`), marcador `.st-mark` sin fondo, resumen dinámico `.verdict-summary` (`14px`, `max-width: 68ch`) y `.verdict-actions` (`.btn.primary` + `.text-action`).
- **Marginalia Figures Ledger (`.marginalia-stats`):** Columna derecha en `#EAE8DC` separada por `1.5px solid #16201C` con 3 filas horizontales planas (`.stat-row`, `padding: 13px 24px`, divisor `1px solid #C8C5B3`): rótulo `.stat-lbl` (`13px` `700`), subtexto `.stat-sub` (`12px` `--muted`) y cifra alineada a la derecha `.stat-fig` (`18px` Fira Code `700` `tabular-nums`, acompañada de `.stat-unit` en Manrope `13px` `600`).

### Buttons & Underlined Text Actions (`.btn`, `.btn.primary`, `.text-action`)
Controles táctiles limpios con radio `2px` y confirmación inline transitoria (`Copiado` / `Descargado` con icono SVG `check` durante `1600ms`).
- **Primario (`.btn.primary`):** Fondo `#9E3818`, borde `1px solid #9E3818`, texto `#FAF9F5`, radio `2px`, `padding: 8px 14px`, `12.5px` `700`, `gap: 6px`; hover en `#7E2A10`.
- **Secundario (`.btn`):** Fondo `#FAF9F4`, borde `1px solid #16201C`, texto `#16201C`, radio `2px`, `padding: 8px 14px`, `12.5px` `700`, `gap: 6px`; hover en `#E3E0CF`.
- **Acción textual subrayada (`.text-action`):** Sin fondo ni borde, `padding: 4px 0`, `12.5px` `700`, `#9E3818`, `text-decoration: underline`, `text-underline-offset: 3px`, `gap: 5px`; hover `#7E2A10`. Se usa en CTA secundario ejecutivo, acciones de gobernanza (`.gov-cta`), copia de `SHA-256` y saltos entre vistas.

### Ledger Toolbar, Underline Filter Tabs & Sort Controls (`.ledger-bar`, `.flt-btn`, `.sort-btn`)
Controles de filtrado por bucket (`Todas`, `Elegibles`, `Por aclarar`, `Excluidas`) y ordenamiento tabular accesible (`aria-pressed`, `aria-sort`).
- **Filtros subrayados (`.flt-btn`):** Sin caja ni fondo (`padding: 6px 2px 10px`, `margin-bottom: -1px`, `border-bottom: 2.5px solid transparent`, `13px` `600`, `#495851`); hover `#16201C`; activo `[aria-pressed="true"]` en `#16201C` `800` con `border-bottom-color: #9E3818`.
- **Ordenamiento (`.sort-btn` + `.sort-ico`):** Botón sin marco en encabezados `th` (`Oferta`, `Precio USD`, `Escala vs #1 · Plazo`) con doble flecha SVG `11×11` (`opacity: 0.35` en reposo; flecha activa `.sort-up`/`.sort-dn` a `opacity: 1` en `#9E3818`); hover en `#9E3818`. Los duplicados `SHA-256` y las ofertas sin dato siempre se anclan al final al reordenar.

### Unboxed Survey Status Markers & 4-Mark Positional Rule Strip (`.st-mark`, `.rule-strip`)
Componentes firma de lectura rápida sin fondos de píldora ni contenedores coloreados.
- **Survey Status Marker (`.st-mark`):** `inline-flex`, `gap: 6px`, `12.5px` `700`, `background: transparent`. Empareja uno de cinco símbolos topográficos inline de `15×15px` (`benchmark` en `#0D5C48`, `station` en `#9E3818`, `partial` en `#7C4A08`, `cross` en `#8F1D1D`, `parallel` en `#505C56`) con su etiqueta en español y atributo `title` completo.
- **4-Mark Positional Rule Strip (`.rule-strip` / `.rule-mark`):** Cuadrícula fija `grid-template-columns: repeat(4, 16px)` (`gap: 6px`) alineada bajo la leyenda `D·C·M·P` (`.th-sub`, `11px` Fira Code). Cada posición corresponde de forma invariable a `R-DUP-001` (`D`), `R-CMP-001`/`R-EXT-001` (`C`), `R-CUR-001` (`M`) y `R-PWR-001` (`P`), renderizando marcas SVG de `13×13px` (`check`, `alert`, `pause`, `cross` o guion `skip` `#96927E` cuando el descarte previo evita evaluar la regla) con `role="img"`, `aria-label` y `title` descriptivo.

### Calibrated Datum Scale Ruler (`_datum_scale_svg`, `.scale-cell`, `.datum-ruler`, `#hatch-hold`)
Gráfico cartográfico en línea generado dinámicamente por `_datum_scale_svg` desde el dominio real de precios (sin valores fijos).
- **Anatomía:** Contenedor `.scale-cell` (`min-width: 116px`, alineado a la derecha) apilando diferencial monetario en `Fira Code` (`Base #1`, `+USD 2.000`, `−USD 25.000*`), regla SVG `112×11px` y plazo de entrega (`Plazo: 21 días`).
- **Codificación visual sobre eje común `#1`:** Regla base (`y=5.5`, `#CFCBB8`) con marcas de extremo (`#9E9A87`) y punto medio (`#C2BEA9`), cruzada por el eje vertical del datum `#1` (`1.5px solid #16201C`, `y=0.8..10.2`):
  - **Oferta líder `#1`:** Barra sólida hasta el datum en `#0D5C48`.
  - **Oferta más económica que `#1` (retenida u observada):** Barra sólida hasta su precio (`#9E3818` en retención técnica, `#0D5C48` si elegible) seguida de un rectángulo de ahorro en juego relleno con `url(#hatch-hold)` (achurado diagonal 45° `#9E3818`, borde `0.7px`) hasta el eje `#1`.
  - **Oferta más costosa que `#1`:** Segmento base neutro en `#6B756E` hasta el eje `#1`, más tramo de sobreprecio en `#7C4A08` (observada) o `#525E58` (neutra).
  - **Duplicado o sin precio:** Línea punteada horizontal (`stroke="#B8B4A0" stroke-dasharray="3 3"`).

### Survey Comparison Table & Mobile Folio Bands (`.cmp-table`, `.cmp-row`, `.m-band`)
Matriz principal de 6 columnas en escritorio sincronizada por clic y teclado con el folio de marginalia, transformada en bandas continuas de borde a borde bajo `<=768px`.
- **Tabla (`.cmp-table`):** Caption explicativa en `#FAF9F4` (`padding: 8px 28px`, borde `#DAD7C7`); `thead th` sobre `#F4F3EC` con `border-bottom: 1px solid #16201C`; celdas `td` (`padding: 13px 12px`, `28px` en primera columna y `20px` en última) con divisores `1px solid #C8C5B3`.
- **Estados de fila (`.cmp-row`):** Reposo `#F4F3EC`; hover `#FAF9F4`; seleccionada (`.selected`) en `#E3E0CF` con borde inferior `#A8A48E`, número `.rank-num` en `#16201C`, retículo `.reticle-ico` visible en `#9E3818` y botón `.offer-btn` en `#9E3818`; duplicada (`.is-dup`) en `#ECEAE0` con tinta `#505C56` (recuperando `#E3E0CF` / `#16201C` / `#9E3818` al seleccionarse).
- **Bandas móviles (`.m-band`):** Reemplazan la tabla bajo `<=768px` sin crear tarjetas flotantes: `padding: 16px 18px`, `border-bottom: 1.5px solid #16201C`, cuadrícula interna `2×2` (`.m-grid`) que preserva la regla `.datum-ruler`, tira `.rule-strip` y botón `.btn.m-inspect-btn`.

### Flush Marginalia Evidence Inspector, Source Viewer & Compact Drawer (`.inspector-folio`, `.insp-tabs`, `.cite-btn`, `.src-box`)
Folio derecho rehundido en `#EAE8DC` (pegajoso a `top: var(--masthead-h, 72px)` en escritorio; cajón fijo de pantalla completa bajo `<=1140px`) con tres pestañas WAI-ARIA (`Reglas y citas`, `Documento fuente`, `Borrador HITL`).
- **Cabecera y pestañas:** `.insp-head` (`padding: 18px 24px 14px`, borde `#C8C5B3`) con título, marcador `.st-mark`, archivo + `SHA-256` truncado y acción `Copiar hash`. `.insp-tabs` (`border-bottom: 1px solid #16201C`) con pestañas `.insp-tab` (`11px 2px`, `border-bottom: 2.5px solid transparent`; activa `#16201C` `800` + borde `#9E3818`). Cada cambio de subpanel reproduce `folioReveal` (`0.18s`, `opacity: .55→1`, `translateY(3px→0)`).
- **Filas planas de reglas (`.rule-list` / `.rule-item`):** Sin subtarjetas; rejilla `18px 1fr` (`padding: 9px 0`, divisores `1px solid #C8C5B3`) con marca SVG, código `.rule-code`, título, veredicto coloreado y detalle (`max-width: 60ch`).
- **Índice de citas y visor fuente (`.cite-list`, `.cite-btn`, `.src-box`):** Rejilla `118px 1fr` (`padding: 8px 0`) con coordenadas subrayadas `.cite-btn` (`Fira Code` `12px` `600`, `#9E3818`, flecha diagonal `12×12`) que saltan directo al visor `.src-box` (`#FAF9F4`, borde `#C8C5B3`, filas `46px 1fr`). Las líneas citadas usan `#F4DFC8` y la línea enfocada `#EFCBA8`, siempre acompañadas del punto `.ln-dot` (`5×5px`, `#9E3818`) y `aria-label`.

### HITL Draft Editor, Governance Queue & Normative Disclosure (`.hitl-notice`, `.field-input`, `.gov-row`, `.method-band`)
Flujo humano obligatorio con aislamiento estricto por proveedor y persistencia local sin backend.
- **Borrador aislado HITL:** Aviso `.hitl-notice` (`#FAF9F4`, `1px solid #C8C5B3`) confirmando ausencia de SMTP y no divulgación de competidores; campos editables `.field-input` (`#FAF9F4`, borde `#B5B19C`, radio `2px`, `padding: 8px 10px`, `:focus` `#9E3818`) guardados en `sessionStorage` para destinatario, firmante y cargo; guarda `.draft-guard` (`#F4DFC8`, borde `#D9A784`, tinta `#7A270D`) visible mientras falte correo o queden `[...]` sin reemplazar; vista previa `.mail-subj` + `.mail-body` (`max-width: 66ch`) y botones `Copiar texto` / `Descargar .eml` (`X-Unsent: 1`).
- **Cola de gobernanza plana (`.gov-row`):** Rejilla `auto 1fr auto` (`gap: 14px`, `padding: 11px 0`, `border-top: 1px solid #C8C5B3`) con checkbox `16×16px` (`accent-color: #9E3818`), código `.gov-code`, responsable `.gov-owner`, descripción (`max-width: 68ch`) y acción `.text-action.gov-cta`. Al marcarse (`.is-done`), aplica tachado directo in-place (`text-decoration: line-through`, color `--muted`), actualiza el contador de marginalia `#kpi-pending-count` y persiste en `localStorage`.
- **Criterios normativos (`.method-band`):** `<details>` plano sobre `#FAF9F4` (`padding: 13px 28px`) con chevron SVG `14×14` que rota `180deg` en `0.18s var(--ease-out)`.

## Do's and Don'ts

### Do:
- **Do** — Construir toda la jerarquía sobre el folio continuo sin sombras (`#F4F3EC` vitela, `#EAE8DC` marginalia, `#FAF9F4` hoja clara, `#E3E0CF` selección) articulado con filetes de `1px` (`#C8C5B3`) y ejes de datum de `1.5px` (`#16201C`).
- **Do** — Reservar `#9E3818` (`--terracotta`) para interacción (`.btn.primary`, `.text-action`, `.cite-btn`, subrayados activos, `.reticle-ico`, `:focus-visible`) y retención técnica ISO 8528-1 (`En aclaración`, `#hatch-hold`), manteniendo `#192823` exclusivo del cabezal superior.
- **Do** — Emparejar siempre cada dictamen y regla con su símbolo SVG topográfico (`15×15px`) o marca posicional (`13×13px` en ranuras fijas `D·C·M·P`) más etiqueta en español, cumpliendo WCAG 2.1 AA sin depender nunca solo del color.
- **Do** — Calibrar todas las reglas de escala inline (`_datum_scale_svg`, `112×11px`) sobre el mismo eje vertical `#1` (`1.5px solid #16201C`) derivado dinámicamente del dominio real de ofertas, usando `url(#hatch-hold)` únicamente para ahorros bloqueados por aclaración.
- **Do** — Servir `Manrope` (`400 800`) y `Fira Code` (`400 700`, `tabular-nums`) desde archivos WOFF2 autoalojados en `./fonts/` para que el folio funcione idéntico offline vía `file://` y desplegado en Vercel.
- **Do** — Mantener la evidencia contextual en el folio derecho de marginalia (`minmax(0, 1.58fr) minmax(380px, 1fr)`), como cajón accesible con retorno de foco y cierre por `Escape` en `<=1140px`, altura táctil de `44px` en `@media (pointer: coarse)`, anulación de animaciones en `prefers-reduced-motion: reduce` y acta monocroma en `@media print`.
- **Do** — Preservar la política HITL (`send_emails_enabled: false`, sin SMTP, borradores `.eml` aislados por proveedor con guarda de `[...]`), derivar todo resumen dinámicamente desde `EvaluationResult` y confinar el aviso de caso ficticio más los enlaces de GitHub al pie de página.

### Don't:
- **Don't** — Reintroducir tarjetas blancas flotantes sobre gris, sombras proyectadas (`box-shadow`), cajas KPI separadas, radios amplios tipo SaaS (`>2px`) ni colores del mundo reemplazado («Plano Unifilar»: azul cobalto `#1B56D6`, azul acero `#102338`, gris frío `#EEF2F6`).
- **Don't** — Envolver estados de oferta, marcas de regla, filtros de tabla o coordenadas de cita en fondos rellenos tipo píldora o chips multicolores; deben permanecer sin caja sobre el papel del folio.
- **Don't** — Cargar tipografías desde Google Fonts u otros CDN externos ni aplicar `Fira Code` a prosa o etiquetas descriptivas (`.stat-unit`, `.cell-sub`).
- **Don't** — Usar caracteres Unicode improvisados (`↕`, `▾`, `↗`, `✓`, `→`, `←`) como iconografía de interfaz ni agregar franjas verticales de acento en los bordes izquierdos de filas o paneles.
- **Don't** — Ocultar o eliminar filas duplicadas `SHA-256` del cuadro comparativo; deben permanecer auditables sobre `#ECEAE0` / `#505C56` y línea de escala punteada `#B8B4A0`.
- **Don't** — Hardcodear cifras o textos del caso ficticio en `src/quote_evaluator/reporter.py`, exponer telemetría LLM en la franja ejecutiva ni habilitar envío automático de correos en los borradores HITL.
