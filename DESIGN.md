---
name: "Quote Evaluator"
description: "Hoja de decisión industrial continua para evaluación auditable de cotizaciones: una sola superficie redondeada, filetes finos y jerarquía tipográfica, sin tarjetas encajonadas."
colors:
  electrical-cobalt: "#1B56D6"
  electrical-cobalt-deep: "#1443AD"
  electrical-cobalt-wash: "#EBF2FF"
  cobalt-selection: "#DBEAFE"
  cobalt-row-rule: "#93C5FD"
  substation-navy: "#102338"
  header-slate-muted: "#B8CBE0"
  substation-sky: "#7DD3FC"
  breaker-emerald: "#0B6B53"
  breaker-emerald-wash: "#E6F6F1"
  clarification-indigo: "#312E81"
  clarification-indigo-wash: "#EEF2FF"
  missing-amber: "#92400E"
  missing-amber-wash: "#FEF3C7"
  fault-crimson: "#991B1B"
  fault-crimson-wash: "#FEE2E2"
  retired-slate: "#475569"
  mineral-slate-ground: "#EEF2F6"
  drafting-white: "#FFFFFF"
  chalk-panel: "#F8FAFC"
  panel-recess: "#F1F5F9"
  duplicate-ash: "#F4F6F9"
  hairline-slate: "#CBD5E1"
  slate-guide: "#94A3B8"
  rule-whisper: "#E2E8F0"
  obsidian-ink: "#0F172A"
  graphite-ink: "#334155"
  steel-muted: "#4B5B6D"
typography:
  display:
    fontFamily: "Barlow, system-ui, -apple-system, sans-serif"
    fontSize: "22px"
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: "-0.015em"
  headline:
    fontFamily: "Barlow, system-ui, -apple-system, sans-serif"
    fontSize: "19px"
    fontWeight: 700
    lineHeight: 1.5
    letterSpacing: "-0.015em"
  title:
    fontFamily: "Barlow, system-ui, -apple-system, sans-serif"
    fontSize: "16px"
    fontWeight: 700
    lineHeight: 1.5
  kpi-figure:
    fontFamily: "JetBrains Mono, ui-monospace, SFMono-Regular, Menlo, monospace"
    fontSize: "18px"
    fontWeight: 700
    lineHeight: 1.25
    fontFeature: "tnum"
  body:
    fontFamily: "Public Sans, system-ui, -apple-system, 'Segoe UI', sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.5
  table-cell:
    fontFamily: "Public Sans, system-ui, -apple-system, 'Segoe UI', sans-serif"
    fontSize: "13px"
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: "Public Sans, system-ui, -apple-system, 'Segoe UI', sans-serif"
    fontSize: "12px"
    fontWeight: 600
    lineHeight: 1.35
  mono-data:
    fontFamily: "JetBrains Mono, ui-monospace, SFMono-Regular, Menlo, monospace"
    fontSize: "12.5px"
    fontWeight: 500
    lineHeight: 1.55
    fontFeature: "tnum"
  table-key:
    fontFamily: "JetBrains Mono, ui-monospace, SFMono-Regular, Menlo, monospace"
    fontSize: "11px"
    fontWeight: 500
    lineHeight: 1.5
    letterSpacing: "0.06em"
rounded:
  none: "0px"
  xs: "3px"
  sm: "4px"
  md: "8px"
  lg: "18px"
  full: "999px"
spacing:
  2xs: "4px"
  xs: "6px"
  sm: "8px"
  md: "12px"
  base: "14px"
  lg: "16px"
  xl: "18px"
  2xl: "24px"
  3xl: "48px"
components:
  top-bar:
    backgroundColor: "{colors.substation-navy}"
    textColor: "{colors.chalk-panel}"
    padding: "12px 24px"
  view-tab:
    backgroundColor: "transparent"
    textColor: "{colors.header-slate-muted}"
    rounded: "{rounded.xs}"
    padding: "6px 11px"
  view-tab-active:
    backgroundColor: "{colors.electrical-cobalt}"
    textColor: "{colors.drafting-white}"
    rounded: "{rounded.xs}"
    padding: "6px 11px"
  button-primary:
    backgroundColor: "{colors.electrical-cobalt}"
    textColor: "{colors.drafting-white}"
    rounded: "{rounded.sm}"
    padding: "8px 13px"
  button-primary-hover:
    backgroundColor: "{colors.electrical-cobalt-deep}"
    textColor: "{colors.drafting-white}"
  button-secondary:
    backgroundColor: "{colors.drafting-white}"
    textColor: "{colors.obsidian-ink}"
    rounded: "{rounded.sm}"
    padding: "8px 13px"
  button-secondary-hover:
    backgroundColor: "{colors.panel-recess}"
    textColor: "{colors.obsidian-ink}"
  button-header:
    backgroundColor: "rgba(255,255,255,.06)"
    textColor: "{colors.chalk-panel}"
    rounded: "{rounded.sm}"
    padding: "7px 11px"
  filter-chip:
    backgroundColor: "{colors.drafting-white}"
    textColor: "{colors.graphite-ink}"
    rounded: "{rounded.sm}"
    padding: "6px 11px"
  filter-chip-active:
    backgroundColor: "{colors.electrical-cobalt}"
    textColor: "{colors.drafting-white}"
    rounded: "{rounded.sm}"
    padding: "6px 11px"
  citation-chip:
    backgroundColor: "{colors.electrical-cobalt-wash}"
    textColor: "{colors.electrical-cobalt}"
    rounded: "{rounded.sm}"
    padding: "3px 9px"
  citation-chip-hover:
    backgroundColor: "{colors.cobalt-selection}"
    textColor: "{colors.electrical-cobalt}"
  status-tag-eligible:
    backgroundColor: "{colors.breaker-emerald-wash}"
    textColor: "{colors.breaker-emerald}"
    rounded: "{rounded.sm}"
    padding: "4px 9px"
  status-tag-hold:
    backgroundColor: "{colors.clarification-indigo-wash}"
    textColor: "{colors.clarification-indigo}"
    rounded: "{rounded.sm}"
    padding: "4px 9px"
  status-tag-warn:
    backgroundColor: "{colors.missing-amber-wash}"
    textColor: "{colors.missing-amber}"
    rounded: "{rounded.sm}"
    padding: "4px 9px"
  status-tag-error:
    backgroundColor: "{colors.fault-crimson-wash}"
    textColor: "{colors.fault-crimson}"
    rounded: "{rounded.sm}"
    padding: "4px 9px"
  status-tag-duplicate:
    backgroundColor: "{colors.panel-recess}"
    textColor: "{colors.retired-slate}"
    rounded: "{rounded.sm}"
    padding: "4px 9px"
  rule-dot:
    rounded: "{rounded.xs}"
    width: "21px"
    height: "21px"
    padding: "3px"
  rank-plate-primary:
    backgroundColor: "{colors.obsidian-ink}"
    textColor: "{colors.drafting-white}"
    rounded: "{rounded.xs}"
    height: "22px"
    padding: "0 5px"
  rank-plate-selected:
    backgroundColor: "{colors.electrical-cobalt}"
    textColor: "{colors.drafting-white}"
    rounded: "{rounded.xs}"
    height: "22px"
    padding: "0 5px"
  table-row-selected:
    backgroundColor: "{colors.electrical-cobalt-wash}"
    textColor: "{colors.electrical-cobalt}"
  panel-box:
    backgroundColor: "{colors.drafting-white}"
    textColor: "{colors.obsidian-ink}"
    rounded: "{rounded.sm}"
    padding: "16px 18px"
  kpi-tile:
    backgroundColor: "{colors.drafting-white}"
    textColor: "{colors.obsidian-ink}"
    rounded: "{rounded.sm}"
    padding: "14px 15px"
  field-input:
    backgroundColor: "{colors.drafting-white}"
    textColor: "{colors.obsidian-ink}"
    rounded: "{rounded.sm}"
    padding: "8px 10px"
  inspector-tab:
    backgroundColor: "transparent"
    textColor: "{colors.steel-muted}"
    padding: "11px 10px"
  inspector-tab-active:
    backgroundColor: "transparent"
    textColor: "{colors.electrical-cobalt}"
    padding: "11px 10px"
---

# Design System: Quote Evaluator

## Overview

**Creative North Star: "Plano Unifilar (Substation Schematic)"**

Quote Evaluator traduce la disciplina gráfica de un plano unifilar de subestación eléctrica (IEC single-line schematic, `seed:845b563114a206d8`) a una mesa de decisión de ingeniería y compras industriales. Cada superficie actúa como un tablero técnico verificable: un cabezal superior en azul acero naval (`#102338`) fija el marco normativo de la solicitud (RFQ, requisito ISO 8528-1, tipo de cambio y marca temporal UTC), mientras el área de trabajo descansa sobre un fondo mineral frío (`#EEF2F6`) donde los paneles blancos (`#FFFFFF`) se delimitan con filetes de pizarra (`#CBD5E1`), alineación tabular estricta e iconografía SVG trazada de extremo a extremo.

El lenguaje visual rechaza deliberadamente la estética de plantillas SaaS o demos técnicas genéricas: elimina fondos beige cálidos, franjas decorativas en bordes izquierdos de tarjetas o filas, «sopa de píldoras» multicolores, indicadores de telemetría de IA en la franja ejecutiva, glifos Unicode improvisados y saltos ciegos entre pestañas desconectadas. La evidencia documental (reglas evaluadas, líneas literales citadas con huella `SHA-256` y borradores aislados Human-in-the-Loop) permanece acoplada junto al cuadro comparativo dentro de un único archivo HTML autocontenido que funciona sin backend, offline (`file://`), en móvil y en impresión firmable (`@media print`).

**Key Characteristics:**
- **Cobalto exclusivo para interacción:** `#1B56D6` (`--action`) señala únicamente controles accionables, estados activos y seleccionados (incluyendo la placa de ranking activa, el título de fila y las flechas de ordenamiento activas), foco de teclado y saltos a citas de línea; nunca decora ni compite con estados normativos.
- **Estados de circuito e iconografía SVG uniforme:** Cada estado de cotización combina un par cromático WCAG 2.1 AA con su glifo SVG unifilar dedicado y etiqueta en español; todos los indicadores direccionales, flechas de ordenamiento, chevrones y confirmaciones usan SVGs inline de trazo `1.5px`–`1.8px`.
- **Bloqueo tabular estricto para cifras y códigos:** `JetBrains Mono` (`400`–`700`, `tabular-nums`) se reserva exclusivamente para cifras numéricas, unidades técnicas, diferenciales, códigos de regla, leyenda `D·C·M·P` y hashes `SHA-256`; las etiquetas y denominadores en prosa permanecen en `Public Sans`.
- **Retiro en escala de grises para duplicados:** Las copias exactas `SHA-256` se conservan en el cuadro bajo `#F4F6F9` y `filter: grayscale(1)` para no contaminar la decisión sin borrar el rastro de auditoría.
- **Jerarquía por filetes, no por sombras:** Planos sobrios separados por bordes de `1px` (`#CBD5E1` / `#E2E8F0`), filetes horizontales `inset` (`#93C5FD`) en filas seleccionadas y una única sombra ambiental casi imperceptible (`0 1px 2px rgba(15,23,42,.05)`).

## Colors

Paleta técnica fría y de alto contraste (todos los pares texto/fondo verificados entre `5.58:1` y `17.85:1` bajo WCAG 2.1 AA), diseñada para que la interacción y los cinco estados normativos jamás se confundan entre sí.

### Primary
- **Electrical Cobalt** (`#1B56D6`, `--action`): Acento interactivo único para botones primarios (`.btn.primary`, `.m-inspect-btn`), pestaña de vista activa (`.view-tab[aria-selected="true"]`), filtro activo (`.flt-btn[aria-pressed="true"]`), placa de ranking y título de fila seleccionada (`.cmp-row.selected .rank-plate` y `.cmp-row.selected .offer-btn`), flecha activa de ordenamiento (`th[aria-sort] .sort-ico`), enlaces accionables (`.link-btn`), indicador de pestaña del inspector (`.insp-tab[aria-selected="true"]`), `caret-color` y anillo `:focus-visible`. Contraste `6.27:1` contra blanco.
- **Electrical Cobalt Deep** (`#1443AD`, `--action-hover`): Estado hover de botones primarios y enlaces interactivos.
- **Electrical Cobalt Wash** (`#EBF2FF`, `--action-soft`): Fondo completo de fila comparativa seleccionada (`.cmp-row.selected`), tarjeta móvil seleccionada (`.m-card.selected`) y chips de salto a cita (`.cite-btn`, borde `#BFDBFE`). Contraste `5.58:1` con `#1B56D6`.
- **Cobalt Selection** (`#DBEAFE`): Fondo de selección de texto (`::selection` con tinta `#0F172A`) y estado hover de `.cite-btn`.
- **Cobalt Row Rule** (`#93C5FD`): Filetes horizontales `inset` superior e inferior de `1px` (`inset 0 1px 0 #93C5FD, inset 0 -1px 0 #93C5FD`) que enmarcan de borde a borde la fila seleccionada (`.cmp-row.selected td`) sin desplazar la geometría de la tabla ni usar franjas laterales.

### Secondary
- **Substation Navy** (`#102338`, `--header-bg`): Barra estructural superior fija (`.top-bar`, con filete inferior `1px solid #0B1929`) y base del favicon SVG. Contraste `15.21:1` con `#F8FAFC`.
- **Header Slate Muted** (`#B8CBE0`, `--header-muted`): Metadatos de RFQ en encabezado y pestañas de vista inactivas sobre `#102338` (`9.59:1`).
- **Substation Sky** (`#7DD3FC`): Emblema esquemático SVG de interruptor unifilar (`.brand-mark`) en el encabezado oscuro (`9.55:1`). Los contenedores translúcidos del encabezado usan `rgba(15,23,42,.38)` (`.view-tabs`), `rgba(148,163,184,.18)` (`.rfq-code`) y `rgba(255,255,255,.06)` a `.14` (`.hdr-btn`).

### Tertiary
- **Breaker Emerald & Wash** (`#0B6B53` sobre `#E6F6F1`, `--ok` / `--ok-bg`): Oferta adjudicable hoy (`Elegible`), reglas aprobadas (`Cumple`), diferencial base (`Base`) y líneas citadas en el visor fuente (`.src-line.cited`). Contraste `5.80:1`.
- **Clarification Indigo & Wash** (`#312E81` sobre `#EEF2FF`, `--hold` / `--hold-bg`): Retención por ambigüedad técnica ISO 8528-1 (`En aclaración`), reglas retenidas y cifra de «Ahorro en aclaración» en el KPI principal. Contraste `10.22:1`.
- **Missing Amber & Wash** (`#92400E` sobre `#FEF3C7`, `--warn` / `--warn-bg`): Oferta observada por datos faltantes (`Observada`), alertas de regla, aviso HITL obligatorio (`.hitl-notice`), línea activa enfocada en visor fuente (`.src-line.focused`, número de línea `#1E293B`), panel de advertencias (`.warn-panel`, borde `#F59E0B`) y contador de acciones HITL. Contraste `6.37:1`. La guarda de corchetes pendientes en borradores (`.draft-guard`) usa tinta `#9A3412` sobre `#FFF7ED` con borde `#FDBA74` (`6.88:1`).
- **Fault Crimson & Wash** (`#991B1B` sobre `#FEE2E2`, `--err` / `--err-bg`): Exclusivamente ofertas rechazadas bajo especificación (`Rechazada`), bloqueadas por error de datos (`Bloqueada`) y reglas fallidas (`Falla`). Contraste `6.80:1`.
- **Retired Slate** (`#475569` sobre `#F1F5F9`, `--dup` / `--dup-bg`): Etiqueta de duplicado exacto `SHA-256` (`Duplicado`) y pulgar de barra de desplazamiento en el visor oscuro `.json-pre` (`#475569` sobre `#0F172A`). Contraste `6.92:1` sobre `#F1F5F9`.

> **Nota de implementación:** Durante la construcción en `src/quote_evaluator/reporter.py`, los tonos semánticos de primer plano (`--ok`, `--hold`, `--warn`, `--err`) se oscurecieron respecto al borrador inicial de dirección (`#0D7A5F`, `#3730A3`, `#B45309`, `#B91C1C`) hasta `#0B6B53`, `#312E81`, `#92400E` y `#991B1B` para garantizar holgura AA sobre lavados tintados y texto pequeño de `12px`.

### Neutral
- **Mineral Slate Ground** (`#EEF2F6`, `--ground`): Lienzo principal de página y pista del scrollbar de documento (`html`); contraste frío que hace destacar los paneles de trabajo sin cansancio visual.
- **Drafting White** (`#FFFFFF`, `--surface`): Paneles de trabajo (`.panel-box`), tarjetas KPI (`.kpi-tile`), cuerpo de tabla, cuerpo del inspector, botones secundarios e inputs.
- **Chalk Panel** (`#F8FAFC`, `--surface-2` y `--header-fg`): Encabezados de tabla y caption, cabecera del inspector (`.insp-head`), cabecera de tarjetas de fuente (`.src-head`), vista previa de correo (`.mail-subj`, `.mail-body`), recuadros contextuales (`.context-callout`), estado hover de filas y texto principal en la barra superior oscura.
- **Panel Recess** (`#F1F5F9`, `--surface-3` y `--dup-bg`): Placas de ranking no líderes (`.rank-plate`), etiquetas de rol en gobernanza (`.gov-role`), hover de botones secundarios y fondo de etiqueta duplicada.
- **Duplicate Ash** (`#F4F6F9`): Fondo de filas y tarjetas móviles marcadas como duplicado (`.is-dup`), combinado con `filter: grayscale(1)`.
- **Hairline Slate** (`#CBD5E1`, `--border`): Bordes estructurales de `1px` en paneles, encabezados de tabla, botones, inputs y separador de pie de página.
- **Slate Guide** (`#94A3B8`): Pulgar del scrollbar delgado en `html` (`scrollbar-color: #94A3B8 #EEF2F6`) y filetes reforzados en `@media print` (`.rfq-code`, `.panel-box`, `.kpi-tile`, `.print-offer`).
- **Rule Whisper** (`#E2E8F0`, `--border-soft`): Divisores internos de `1px` entre filas de tabla, ítems de reglas, filas de gobernanza y líneas de código fuente; además actúa como tinta clara en el visor oscuro de JSON (`.json-pre`) y en el chip `.rfq-code`.
- **Obsidian Ink** (`#0F172A`, `--ink`): Tinta principal (`17.85:1` sobre blanco), placa de ranking líder (`.rank-plate.rank-1`) y fondo oscuro del visor `audit_log.json` (`.json-pre`, `14.48:1` con `#E2E8F0`).
- **Graphite Ink** (`#334155`, `--ink-2`): Texto narrativo secundario (`.verdict-copy`, `.gov-main`, `.rule-detail`, `.context-callout`, `.method-list`) y tinta atenuada de ofertas duplicadas (`10.35:1` sobre blanco).
- **Steel Muted** (`#4B5B6D`, `--muted`): Encabezados de columna, leyenda `.th-key`, captions, subetiquetas (`.cell-sub`, `.kpi-lbl`, `.kpi-sub`, `.kpi-denom`), pestañas inactivas del inspector, números de línea no citados y pie de página (`6.96:1` sobre blanco, `6.19:1` sobre `#EEF2F6`).

### Named Rules
**The Action-Only Cobalt Rule.** El azul cobalto eléctrico (`#1B56D6`, `--action`) se reserva de forma estricta para controles interactivos, estados activos y seleccionados (pestaña activa, filtro activo, placa `.rank-plate` y título `.offer-btn` de la fila seleccionada, flecha activa de ordenamiento `.sort-ico`), chips de cita navegables y anillos `:focus-visible`. Si un elemento en pantalla no responde a clic o teclado, nunca debe llevar `#1B56D6`.

**The Circuit-State Semantics Rule.** Ningún estado normativo de oferta ni de regla se comunica únicamente mediante color: cada estado combina su par semántico (`--ok`, `--hold`, `--warn`, `--err` o `--dup`) con su glifo SVG unifilar dedicado (`closed`, `open`, `warn`, `err`, `dup` o marca de regla `12×12`) y etiqueta textual explícita en español.

**The Grayscale Retirement Rule.** Toda cotización excluida por duplicado exacto (`SHA-256`) permanece visible en el cuadro comparativo para integridad de auditoría, pero se retira visualmente con fondo `#F4F6F9`, tinta `#334155` y `filter: grayscale(1)`; al ser seleccionada para inspección, recupera contraste cromático normal (`filter: none`, fondo `#EBF2FF` con filetes horizontales `#93C5FD`) mientras dura el examen.

## Typography

**Display / Body / Label-Mono Fonts:** `Barlow` (pesos `500`, `600`, `700`; respaldo `system-ui, -apple-system, sans-serif`) aporta geometría industrial compacta para el título de la RFQ, el veredicto ejecutivo y los encabezados de sección. `Public Sans` (pesos `400`, `500`, `600`, `700`; respaldo `system-ui, -apple-system, 'Segoe UI', sans-serif`) sostiene la lectura técnica densa entre `12px` y `14px`, además de las unidades y denominadores en prosa dentro de KPIs (`.kpi-unit`, `.kpi-denom`) y sublíneas de tabla (`.cell-sub`). `JetBrains Mono` (pesos cargados nativamente `400`, `500`, `600`, `700`; respaldo `ui-monospace, SFMono-Regular, Menlo, monospace`) bloquea exclusivamente cifras numéricas, tasas FX, diferenciales, códigos de regla, leyenda `D·C·M·P` y hashes en columna exacta con `font-variant-numeric: tabular-nums`.

### Hierarchy
- **Display** (`Barlow`, `700`, `22px` en escritorio / `21px` en `<=768px`, line-height `1.2`, tracking `-0.015em`, `text-wrap: balance`): Título principal de la solicitud (`h1`) dentro de `.top-bar`.
- **Headline** (`Barlow`, `700`, `19px` en `.verdict-head h2` / `17px` en `<=768px`; `18px` en `.view-head h2`, line-height `1.5`, tracking `-0.015em`, `text-wrap: balance`): Titular del veredicto preliminar adjudicable y títulos de las vistas secundarias (`Fuentes` y `Audit JSON`).
- **Title** (`Barlow`, `700`, `16px` en `.insp-title-row h2` y `15.5px` en `.section-title` / `.gov-head h2`, line-height `1.5`): Encabezado de oferta activa en el Inspector de evidencia y títulos de módulos del área de trabajo.
- **KPI Figure** (`JetBrains Mono`, `700`, `18px` en escritorio / `14.5px` en `<=768px`, line-height `1.25`, `tabular-nums`): Valor numérico dentro de `.kpi-val` (`<span class="mono">`). El contenedor `.kpi-val` usa `Public Sans` (`700`) para que sus acompañantes en prosa permanezcan proporcionales: `.kpi-unit` (`15px`, peso `600`, p. ej. `acciones`) y `.kpi-denom` (`13px` / `11.5px` en móvil, peso `500`, `--muted`, p. ej. `/ 4 recibidas`).
- **Body** (`Public Sans`, `400`, `14px` base en `body` y `700` en `.m-title`; `13.5px` en `.verdict-copy` con line-height `1.58` y `.rationale-box` con line-height `1.55`): Narrativa ejecutiva y racional de decisión con medida controlada (`max-width: 66ch` en veredicto, notas metodológicas y cuerpo de borrador; `64ch` en racional y callouts; `60ch` en detalle de reglas).
- **Table Cell & UI Controls** (`Public Sans`, `400`–`600`, `13px`, line-height `1.5`; `12.5px` peso `600` en `.view-tab`, `.hdr-btn`, `.flt-btn`, `.btn`, `.link-btn`, `.meta-line`): Datos de tabla comparativa, fila de gobernanza, pestañas del inspector, inputs y botones de acción.
- **Label & Micro-Metadata** (`Public Sans`, `600`, `12px`, line-height `1.35`): Encabezados `th`, captions, etiquetas `.st-tag`, `.kpi-lbl`, `.kpi-sub`, `.cell-sub`, `.gov-role`, `.field-lbl` y pie de página. Los subtítulos de sección internos del inspector (`.insp-section-hd`) emplean `12px`, peso `700`, mayúsculas, tracking `0.04em` y `margin: 0 0 8px` en `--muted`.
- **Mono Data & Audit Code** (`JetBrains Mono`, `400`–`700`, `12.5px`, line-height `1.55`, `tabular-nums`; `12px` en `.rfq-code`, `.cite-btn`, `.mini-btn`, `.rule-code`, `.rank-plate`): Visor de documentos fuente (`.src-box`, `.src-body`), registro `audit_log.json` (`.json-pre`), citas por línea, códigos de regla y huellas `SHA-256`.
- **Table Key** (`JetBrains Mono`, `500`, `11px`, line-height `1.5`, tracking `0.06em`, `--muted`): Leyenda compacta `.th-key` (`D·C·M·P`) bajo el encabezado de la columna `Reglas`.

### Named Rules
**The Tabular Lock Rule.** Toda cifra financiera, potencia declarada, diferencial frente a `#1`, plazo de entrega, valor numérico de KPI, código de regla y número de línea fuente utiliza `JetBrains Mono` (`400`–`700`) con `font-variant-numeric: tabular-nums` y alineación derecha (`.r`) en celdas numéricas de tabla, mientras las palabras en prosa (`.kpi-unit`, `.kpi-denom` y etiquetas en `.cell-sub`) permanecen en `Public Sans` para separar con nitidez magnitud y narrativa.

## Layout

Contenedor principal centrado de ancho máximo `1440px` con márgenes laterales de `24px` en escritorio (`14px` en `<=768px`, `16px` en pie móvil). El espacio vertical respira con `padding: 18px 24px 48px` en `main`, precedido por la barra superior fija (`.top-bar`, `position: sticky; top: 0; z-index: 30; padding: 12px 24px` en `.top-inner`). Tanto el documento (`html`: `scrollbar-color: #94A3B8 #EEF2F6`) como el visor oscuro de JSON (`.json-pre`: `scrollbar-color: #475569 #0F172A`) emplean `scrollbar-width: thin`.

- **Franja de decisión asimétrica (`.decision-strip`):** Cuadrícula de dos columnas `minmax(0, 7fr) minmax(0, 5fr)` (~58% / 42%) con `gap: 14px` y `margin-bottom: 18px`, emparejando el veredicto ejecutable a la izquierda (`.verdict-actions` con `gap: 14px`) con una tira de exactamente 3 cifras de compras (`.kpi-strip`: `repeat(3, minmax(0, 1fr))`, `gap: 12px`) a la derecha.
- **Mesa de trabajo split-pane (`.workbench`):** Cuadrícula `minmax(0, 1.72fr) minmax(380px, 1fr)` (~63% / 37%) con `gap: 16px` y `align-items: start`. La columna izquierda (`.left-col`, `gap: 16px`) apila el cuadro comparativo, la cola de gobernanza HITL y los criterios normativos colapsables; la columna derecha fija el Inspector de evidencia contextual (`.inspector`, `position: sticky; top: 76px`), cuyas subsecciones separan sus encabezados `.insp-section-hd` con `margin: 0 0 8px`.
- **Vista de documentos fuente (`.src-grid`):** Cuadrícula simétrica `repeat(2, minmax(0, 1fr))` con `gap: 14px`, colapsando a una columna en `<=768px`.
- **Ritmo de espaciado:** Escala observada de `4px` (`2xs`), `6px` (`xs`), `8px` (`sm`), `12px` (`md`), `14px` (`base`), `16px` (`lg`), `18px` (`xl`), `24px` (`2xl`) y `48px` (`3xl`), con relleno interior estándar de paneles en `16px 18px` (`.verdict-box`, `.gov-box`, `.json-panel`), `14px 15px` (`.kpi-tile`) y `16px` (`.insp-body`).
- **Breakpoints y medios adaptativos:**
  - `<=1120px` (tablet / escritorio compacto): `.decision-strip` y `.workbench` pasan a `1fr`; `.inspector` deja de ser lateral y opera como cajón de pantalla completa (`position: fixed; inset: 0; z-index: 50; border-radius: 0; border: none`) con botón de retorno `.insp-back`.
  - `<=768px` (móvil): `.top-bar` pasa a `position: static`; `.table-shell` se oculta y da paso a tarjetas apiladas `.mobile-cards`; `.view-tabs` pasa a rejilla de 3 columnas iguales y `.hdr-actions` a 2 columnas; `.kpi-strip` reduce el `gap` a `8px`; `.gov-row`, `.src-grid` y `.draft-fields` colapsan a `1fr`.
  - `@media (pointer: coarse)`: Todos los controles accionables (`.hdr-btn`, `.flt-btn`, `.btn`, `.cite-btn`, `.link-btn`, `.mini-btn`, `.insp-tab`, `.view-tab`, `.m-inspect-btn`) aseguran altura táctil mínima de `44px`.
  - `@media (prefers-reduced-motion: reduce)`: Desactiva `scroll-behavior` y anula todas las transiciones y animaciones (`transition: none !important; animation: none !important`).
  - `@media print`: Genera un dossier monocromo (`11pt` sobre `#FFFFFF` con texto `#000000` y borde de encabezado `2px solid #000000`), oculta pestañas, filtros, botones e inspector interactivo, fuerza la tabla completa visible y revela `.print-only` con el anexo completo de reglas y citas por oferta (`break-inside: avoid`).

## Elevation & Depth

La profundidad del sistema es deliberadamente plana y arquitectónica: separa planos mediante pasos tonales fríos (`#EEF2F6` lienzo → `#FFFFFF` panel de trabajo → `#F8FAFC` cabeceras y franjas de contexto → `#F1F5F9` elementos empotrados) reforzados por filetes continuos de `1px`. No utiliza sombras duras, tarjetas flotantes con desenfoque ni elevación teatral.

**Shadow Vocabulary:**
- `panel-ambient`: `0 1px 2px rgba(15, 23, 42, 0.05)` (`--shadow`) — Única elevación exterior del sistema; se aplica exclusivamente a `.panel-box`, `.kpi-tile` y `.m-card` para anclar los bloques sobre el fondo mineral `#EEF2F6`. Se elimina por completo (`box-shadow: none`) en `@media print`.
- `selected-row-inset`: `inset 0 1px 0 #93C5FD, inset 0 -1px 0 #93C5FD` — Filete horizontal `inset` de `1px` aplicado a `.cmp-row.selected td` para delimitar arriba y abajo la fila activa del cuadro comparativo sin alterar la altura de fila ni recurrir a franjas laterales.

**Stacking Contexts:**
- Barra superior fija (`.top-bar`): `z-index: 30`.
- Inspector en modo cajón compacto (`<=1120px`, `.inspector`): `z-index: 50`.

### Named Rules
**The Hairline Before Shadow Rule.** Toda delimitación estructural entre regiones de datos se resuelve primero con filetes de `1px` (`#CBD5E1` en perímetros de paneles y controles, `#E2E8F0` en separadores internos de filas y `inset 0 1px 0 #93C5FD, inset 0 -1px 0 #93C5FD` en la fila seleccionada) junto a un salto sutil de luminancia; la elevación exterior queda restringida al valor único `--shadow` y nunca crece en hover ni en estados activos.

## Shapes

Geometría sobria de instrumento de tablero eléctrico: esquinas mecanizadas y uniformes, sin píldoras completas en botones ni radios blandos de interfaz consumer.

- **Radio base (`4px`, `--radius`):** Aplicado consistentemente a `.panel-box`, `.kpi-tile`, `.m-card`, `.btn`, `.flt-btn`, `.hdr-btn`, `.mini-btn`, `.st-tag`, `.cite-btn`, `.rfq-code`, `.view-tabs`, `.field-input`, `.search-input`, `.src-box`, `.json-pre`, `.context-callout`, `.hitl-notice`, `.draft-guard`, `.mail-subj` y `.mail-body`.
- **Radio micro (`3px`):** Reservado para piezas encajadas dentro de contenedores mayores: `.view-tab`, `.rank-plate`, `.rule-dot` (`21×21px`) y `.gov-role`.
- **Sin radio (`0px`):** Inspector a pantalla completa bajo `<=1120px`.
- **Círculo completo (`999px`):** Uso único y estricto en `.ln-dot` (`6×6px`), el punto indicador junto a números de línea citados o enfocados en el visor fuente.
- **Indicadores lineales y trazos:** Bordes exteriores `1px solid #CBD5E1`, divisores internos `1px solid #E2E8F0`, filetes horizontales `inset` de `1px` en `#93C5FD` para fila seleccionada y subrayado activo de `2px solid #1B56D6` en pestañas del inspector. Sin barras ni franjas verticales en bordes izquierdos.
- **Iconografía SVG trazada (cero glifos Unicode en controles):** Todos los iconos se renderizan como SVGs inline con `stroke-linecap="round"` y `stroke-linejoin="round"`: emblema de subestación `26×26` (`1.75px`), símbolos unifilares de circuito `16×16` (`1.6px`–`1.75px`), acciones de cabecera y chevron colapsable `.chev-ico` `14×14` (`1.5px`–`1.7px`), flechas direccionales (`arrow-r`, `arrow-l`), indicador de ordenamiento `.sort-ico` (`1.65px`) y marca de confirmación `check` (`1.8px`) en `13×13`, y marcas de regla (`1.8px`) más flecha diagonal de cita (`1.7px`) en `12×12`.

## Components

Todos los controles interactivos comparten `:focus-visible { outline: 2px solid #1B56D6; outline-offset: 2px; }` y transiciones breves de `0.12s` a `0.16s ease` (anuladas bajo `prefers-reduced-motion: reduce`).

### Top Shell Bar & View Switcher (`.top-bar`, `.view-tabs`, `.hdr-btn`)
Cabecera de control fija en `#102338` con filete inferior `#0B1929` que ancla la identidad de la licitación y los accesos globales de exportación.
- **Anatomía y relleno:** `.top-inner` (`12px 24px`, `gap: 16px`), emblema `.brand-mark` (`#7DD3FC`), `h1` (`22px` Barlow `700`), chip `.rfq-code` (`2px 8px`, `4px`, `rgba(148,163,184,.18)`, texto `#E2E8F0`), metadatos `.meta-line` (`#B8CBE0`, `12.5px`).
- **View Switcher (WAI-ARIA `tablist`):** Contenedor `.view-tabs` (`padding: 3px`, `4px`, `rgba(15,23,42,.38)`, borde `rgba(148,163,184,.25)`). Botones `.view-tab` (`6px 11px`, `3px`, `12.5px` `600`, `#B8CBE0`) con hover en `rgba(255,255,255,.08)` / `#FFFFFF`, estado activo `[aria-selected="true"]` en `#1B56D6` / `#FFFFFF` y navegación por flechas, `Home`/`End` y atajos `1`/`2`/`3`.
- **Acciones de cabecera (`.hdr-btn`):** `7px 11px`, `4px`, borde `rgba(184,203,224,.35)`, fondo `rgba(255,255,255,.06)`, tinta `#F8FAFC`; hover en `rgba(255,255,255,.14)` con borde `#CBD5E1`.

### Executive Decision Strip & KPI Tiles (`.verdict-box`, `.kpi-tile`)
Bloque asimétrico superior dedicado exclusivamente a la decisión de adjudicación y tres cifras de negocio.
- **Verdict Card (`.verdict-box`):** Panel `.panel-box` (`#FFFFFF`, `1px solid #CBD5E1`, `4px`, `padding: 16px 18px`, `--shadow`) con titular `h2` (`19px`), etiqueta `.st-tag`, resumen acotado a `66ch` y enlaces directos `.link-btn` (`gap: 14px`) con flecha SVG `13×13` al borrador o respaldo de la oferta clave.
- **KPI Tiles (`.kpi-tile`):** Tres módulos iguales (`padding: 14px 15px`, `4px`, `1px solid #CBD5E1`, `--shadow`), apilando etiqueta (`12px` `600` `--muted`), figura numérica `<span class="mono">` (`18px` JetBrains Mono `700` `tabular-nums`, acompañada de `.kpi-unit` `15px` o `.kpi-denom` `13px` en `Public Sans`) y sublínea operativa (`12px` `--muted`).

### Buttons & Action Links (`.btn`, `.mini-btn`, `.link-btn`, `.m-inspect-btn`)
Controles compactos `inline-flex` con esquinas de `4px`, iconos SVG alineados (`gap: 5px`–`6px`) y confirmación transitoria (`Copiado` / `Descargado` con SVG `check` `13×13` durante `1600ms`).
- **Primario (`.btn.primary`):** Fondo `#1B56D6`, borde `#1B56D6`, texto `#FFFFFF`, `padding: 8px 13px`, `12.5px` `600`, `gap: 6px`. Hover en `#1443AD`.
- **Secundario (`.btn`):** Fondo `#FFFFFF`, borde `1px solid #CBD5E1`, texto `#0F172A`, `padding: 8px 13px`, `12.5px` `600`, `gap: 6px`. Hover en `#F1F5F9` con borde `#4B5B6D`.
- **Botón técnico compacto (`.mini-btn`):** `JetBrains Mono` `12px`, `padding: 4px 8px`, `gap: 5px`, fondo `#FFFFFF`, borde `#CBD5E1`, texto `#334155`; hover con borde y texto `#1B56D6`. Usado para copiar `SHA-256`.
- **Enlace accionable (`.link-btn`):** Sin fondo ni borde, `padding: 4px 2px`, `gap: 5px`, `12.5px` `600`, `#1B56D6` con subrayado (`text-underline-offset: 3px`) y flecha SVG `13×13`; hover `#1443AD`.
- **Botón de inspección móvil (`.m-inspect-btn`):** Fondo `#1B56D6`, texto `#FFFFFF`, `padding: 10px 14px`, `gap: 6px`, `min-height: 44px`, flecha SVG `13×13`, hover `#1443AD`.

### Filter Chips & Sort Controls (`.flt-btn`, `.sort-btn`, `.th-key`)
Controles de filtrado por bucket (máximo 4) y ordenamiento tabular accesible (`aria-pressed`, `aria-sort`).
- **Filtros (`.flt-btn`):** `padding: 6px 11px`, `4px`, borde `1px solid #CBD5E1`, fondo `#FFFFFF`, tinta `#334155`, `12.5px` `600`. Hover en borde y texto `#1B56D6`; activo `[aria-pressed="true"]` en `#1B56D6` sólido con tinta `#FFFFFF`.
- **Ordenamiento (`.sort-btn` + `.sort-ico`):** Botón `inline-flex` (`gap: 4px`) sin marco en encabezados `th`, hereda `12px` `600` `#4B5B6D`; hover `#1B56D6`; columna activa `[data-active="true"]` en `#0F172A`. Su icono SVG `13×13` (`.sort-ico`) atenúa ambas flechas a `opacity: .38` (`0.12s ease`) y enciende `.sort-up` o `.sort-dn` a `opacity: 1` en `#1B56D6` según `th[aria-sort]`.
- **Leyenda de reglas (`.th-key`):** Sublínea monoespaciada `D·C·M·P` (`11px`, `500`, tracking `0.06em`, `--muted`) bajo `Reglas` para decodificar las cuatro celdas de verificación sin depender de tooltip.

### Status Tags, Rank Plates & 4-Cell Rule Strip (`.st-tag`, `.rank-plate`, `.rule-strip`)
Componentes firma del lenguaje Plano Unifilar para leer cumplimiento normativo de un vistazo.
- **Status Tag (`.st-tag`):** `display: inline-flex`, `gap: 6px`, `padding: 4px 9px`, `4px`, `12px` `600`, combina glifo SVG de circuito `16×16` y texto en uno de cinco pares semánticos (`tone-ok`, `tone-hold`, `tone-warn`, `tone-err`, `tone-dup`).
- **Rank Plate (`.rank-plate`):** Placa monoespaciada (`min-width: 26px`, `height: 22px`, `padding: 0 5px`, `3px`, `12px` `700`, transición `0.12s ease`) en `#F1F5F9` / `#0F172A`; la oferta líder `#1` (`.rank-1`) invierte a `#0F172A` / `#FFFFFF`; al seleccionarse su fila (`.cmp-row.selected .rank-plate`), pasa a `#1B56D6` / `#FFFFFF`.
- **4-Cell Rule Strip (`.rule-strip` / `.rule-dot`):** Fila de 4 celdas cuadradas (`21×21px`, `padding: 3px`, `3px`, `gap: 3px`) con íconos SVG `12×12` (`check`, `alert`, `pause`, `cross`) coloreados por resultado (`tone-ok`, `tone-warn`, `tone-hold`, `tone-err`) y descripción accesible `aria-label` + `title`.

### Comparison Matrix & Mobile Cards (`.cmp-table`, `.cmp-row`, `.m-card`)
Tabla de decisión principal en escritorio que sincroniza clic/teclado con el inspector lateral, con equivalente en tarjetas para móvil (`<=768px`).
- **Tabla (`.cmp-table`):** Encabezado y caption en `#F8FAFC` con borde inferior `#CBD5E1`; celdas de cuerpo con `padding: 10px 8px` (`.col-offer` con `padding-left: 10px`) y divisores `1px solid #E2E8F0`. Sublíneas descriptivas (`.cell-sub`) en `Public Sans` con solo cifras/plazos en `<span class="mono">`.
- **Estados de fila (`.cmp-row`):** Hover `#F8FAFC`; seleccionada (`.selected`) con lavado completo `#EBF2FF`, filetes horizontales `inset 0 1px 0 #93C5FD, inset 0 -1px 0 #93C5FD`, placa `.rank-plate` en `#1B56D6` / `#FFFFFF` y botón `.offer-btn` en `#1B56D6` (sin franja vertical lateral); duplicada (`.is-dup`) en `#F4F6F9` con `filter: grayscale(1)` y restaurada (`filter: none`) al seleccionarse.
- **Tarjetas móviles (`.m-card`):** `#FFFFFF`, `1px solid #CBD5E1`, `4px`, `padding: 14px`, cuadrícula interna `2×2` de métricas separada por `#E2E8F0`; seleccionada en borde `#1B56D6` y fondo `#EBF2FF`.

### Contextual Evidence Inspector & Source Viewer (`.inspector`, `.insp-tabs`, `.cite-btn`, `.src-box`)
Panel lateral pegajoso (`top: 76px`) con tres pestañas WAI-ARIA (`Reglas y citas`, `Documento fuente`, `Borrador HITL`).
- **Cabecera y pestañas:** `.insp-head` en `#F8FAFC` (`14px 16px`, borde inferior `#CBD5E1`); `.insp-tab` (`11px 10px`, `13px` `600`, `#4B5B6D`, borde inferior `2px transparent`) con hover `#0F172A` y activo `#1B56D6` + `border-bottom-color: #1B56D6`. Cada subsección separa su rótulo `.insp-section-hd` con `margin: 0 0 8px`.
- **Citation Chip (`.cite-btn`):** `JetBrains Mono` `12px` `600`, `display: inline-flex`, `gap: 5px`, `padding: 3px 9px`, `4px`, fondo `#EBF2FF`, borde `#BFDBFE`, texto `#1B56D6` con flecha diagonal SVG `12×12`; hover en `#DBEAFE` con borde `#1B56D6`. Al activarse salta directamente a la línea exacta del documento fuente.
- **Source Line Viewer (`.src-box` / `.src-line`):** Borde `#CBD5E1`, `4px`, cuadrícula `46px 1fr` por línea (`padding: 4px 12px`, divisor `#E2E8F0`). Línea citada (`.cited`) en `#E6F6F1` con número y punto `.ln-dot` en `#0B6B53`; línea enfocada (`.focused`) en `#FEF3C7` con número `#1E293B` en peso `700`.

### HITL Draft Editor, Governance Checklist & Method Disclosure (`.field-input`, `.gov-row`, `.method-note`)
Flujo aislado por proveedor con prevención explícita de envío automático, verificación local de revisión humana y criterios metodológicos colapsables.
- **Aviso HITL y guarda de corchetes:** `.hitl-notice` (`11px 13px`, `4px`, `#FEF3C7` / `#92400E`); `.draft-guard` (`9px 12px`, `4px`, `#FFF7ED`, borde `#FDBA74`, tinta `#9A3412`) visible mientras falte destinatario o queden `[...]` sin completar.
- **Campos editables (`.field-input`, `.search-input`):** Fondo `#FFFFFF`, borde `1px solid #CBD5E1`, `4px`, `padding: 8px 10px` (`8px 12px` en búsqueda), `13px`; estado `:focus` cambia borde a `#1B56D6` y mantiene anillo `:focus-visible`.
- **Cola de gobernanza (`.gov-row`):** Rejilla `auto 1fr auto` (`gap: 12px`, `padding: 12px 0`, borde superior `#E2E8F0`) con checkbox `16×16px` (`accent-color: #1B56D6`), código monoespaciado, etiqueta de rol (`.gov-role`, `#F1F5F9`, `3px`) y acción directa al inspector con flecha SVG `13×13`; al marcarse (`.is-done`) tacha la descripción en `--muted` y persiste en `localStorage`.
- **Criterios normativos (`.method-note`):** Contenedor `<details>` con `padding: 12px 16px` y chevron inline SVG `.chev-ico` (`14×14`, rotación `180deg` en `0.16s ease` cuando `[open]`).

## Do's and Don'ts

### Do:
- **Do** — Reservar `#1B56D6` (`--action`) estrictamente para controles interactivos, selecciones activas (fila completa en `#EBF2FF` con filetes horizontales `inset` `#93C5FD` + placa `.rank-plate` `#1B56D6` + flecha activa `.sort-ico`), chips de cita y foco de teclado (`2px solid #1B56D6`, offset `2px`).
- **Do** — Emparejar siempre cada estado de cotización con su glifo SVG de circuito (`16×16`) y su etiqueta textual en español sobre los pares verificados (`#0B6B53`/`#E6F6F1`, `#312E81`/`#EEF2FF`, `#92400E`/`#FEF3C7`, `#991B1B`/`#FEE2E2`, `#475569`/`#F1F5F9`), utilizando SVGs inline (`1.5px`–`1.8px`) para toda flecha, chevron, indicador de ordenamiento o marca de confirmación.
- **Do** — Restringir `JetBrains Mono` (`400`–`700`, `tabular-nums`) a cifras numéricas, unidades técnicas, tasas FX, códigos de regla, leyenda `D·C·M·P` y líneas fuente, manteniendo las unidades en prosa (`.kpi-unit`, `.kpi-denom`) y sublíneas descriptivas (`.cell-sub`) en `Public Sans`.
- **Do** — Mantener la evidencia (reglas, citas literales y borrador HITL) accesible en el panel lateral junto al cuadro comparativo (`minmax(0, 1.72fr) minmax(380px, 1fr)`) y como cajón completo bajo `<=1120px`.
- **Do** — Preservar los objetivos táctiles de `44px` bajo `@media (pointer: coarse)`, la anulación de transiciones en `@media (prefers-reduced-motion: reduce)`, los scrollbars delgados temáticos (`#94A3B8 #EEF2F6` y `#475569 #0F172A`) y la hoja imprimible monocroma en `@media print`.
- **Do** — Derivar todo veredicto, resumen de ahorros y nota normativa dinámicamente desde `EvaluationResult`, manteniendo cualquier aviso de caso demostrativo exclusivamente en el pie de página.

### Don't:
- **Don't** — Introducir fondos cálidos beige, franjas de acento en bordes izquierdos de tarjetas o filas de tabla, radios amplios tipo SaaS (`>4px` en paneles o botones) ni sombras exteriores fuera de `0 1px 2px rgba(15,23,42,.05)`.
- **Don't** — Usar `#1B56D6` (`--action`) para etiquetas de estado estáticas, encabezados decorativos o métricas no clicables.
- **Don't** — Emplear caracteres Unicode (`↕`, `▾`, `↗`, `✓`, `→`, `←`) como iconografía de interfaz ni aplicar `JetBrains Mono` a etiquetas o sublíneas en prosa.
- **Don't** — Colocar telemetría del motor de extracción (llamadas LLM, caché o costo IA) en la franja ejecutiva de KPIs; ese detalle vive únicamente en la vista `Audit JSON` o en el pie fuera de modo demo.
- **Don't** — Ocultar o eliminar filas duplicadas `SHA-256` del cuadro comparativo; deben permanecer auditables bajo retiro visual en escala de grises (`#F4F6F9` + `filter: grayscale(1)`).
- **Don't** — Depender únicamente del color en estados, marcas de regla o líneas citadas, ni hardcodear datos del caso ficticio o habilitar envío SMTP automático en los borradores HITL.
