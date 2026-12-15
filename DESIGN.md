---
name: "Quote Evaluator"
description: "Mesa de evaluación auditable de cotizaciones: cabecera clara, veredicto con comparación rápida, cuatro tarjetas KPI accionables, cuadro comparativo en tarjeta e inspector de evidencia fijo. Basado en el rediseño aportado por el usuario (diciembre 2026)."
colors:
  ground: "#F3F5F8"
  surface: "#FFFFFF"
  surface-2: "#F8F9FB"
  surface-3: "#F1F3F6"
  line: "#E3E7ED"
  line-soft: "#EDF0F4"
  ink: "#0B1220"
  ink-2: "#1F2937"
  muted: "#5B6676"
  muted-2: "#475467"
  action: "#2347D9"
  action-hover: "#1B3BB8"
  action-soft: "#EEF2FF"
  ok: "#0B6B53"
  ok-bg: "#E7F5EF"
  hold: "#3730A3"
  hold-bg: "#EEF0FF"
  warn: "#8A4B00"
  warn-bg: "#FDF1DC"
  err: "#991B1B"
  err-bg: "#FDE8E8"
  dup: "#475467"
  dup-bg: "#F1F3F6"
typography:
  display:
    fontFamily: "Inter, system-ui, -apple-system, 'Segoe UI', sans-serif"
    fontSize: "28px"
    fontWeight: 700
    lineHeight: 1.15
    letterSpacing: "-0.025em"
  section-title:
    fontFamily: "Inter, system-ui, -apple-system, 'Segoe UI', sans-serif"
    fontSize: "16px"
    fontWeight: 700
    lineHeight: 1.5
    letterSpacing: "-0.01em"
  hero-price:
    fontFamily: "JetBrains Mono, ui-monospace, SFMono-Regular, Menlo, monospace"
    fontSize: "34px"
    fontWeight: 600
    lineHeight: 1.15
    letterSpacing: "-0.03em"
  kpi-figure:
    fontFamily: "JetBrains Mono, ui-monospace, SFMono-Regular, Menlo, monospace"
    fontSize: "18px"
    fontWeight: 600
    lineHeight: 1.3
    fontFeature: "tnum"
  body:
    fontFamily: "Inter, system-ui, -apple-system, 'Segoe UI', sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.5
  table-head:
    fontFamily: "Inter, system-ui, -apple-system, 'Segoe UI', sans-serif"
    fontSize: "11px"
    fontWeight: 600
    lineHeight: 1.5
    letterSpacing: "0.06em"
    textTransform: "uppercase"
  table-cell:
    fontFamily: "Inter, system-ui, -apple-system, 'Segoe UI', sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.5
  kicker:
    fontFamily: "Inter, system-ui, -apple-system, 'Segoe UI', sans-serif"
    fontSize: "11px"
    fontWeight: 700
    lineHeight: 1.5
    letterSpacing: "0.08em"
    textTransform: "uppercase"
rounded:
  xs: "6px"
  sm: "8px"
  md: "10px"
  lg: "12px"
  card: "14px"
  pill: "999px"
spacing:
  xs: "6px"
  sm: "8px"
  md: "12px"
  lg: "16px"
  xl: "20px"
  2xl: "24px"
  3xl: "28px"
components:
  top-bar:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    borderBottom: "1px solid {colors.line}"
    padding: "11px 28px"
  view-tab:
    backgroundColor: "transparent"
    textColor: "#4A5565"
    rounded: "{rounded.sm}"
    height: "34px"
    padding: "0 13px"
  view-tab-active:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.sm}"
    shadow: "0 1px 2px rgba(11,18,32,.1)"
  card:
    backgroundColor: "{colors.surface}"
    border: "1px solid {colors.line}"
    rounded: "{rounded.card}"
    shadow: "0 1px 2px rgba(11,18,32,.04)"
  button-primary:
    backgroundColor: "{colors.action}"
    textColor: "#FFFFFF"
    rounded: "{rounded.sm}"
    height: "38px"
    padding: "0 14px"
  button-secondary:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink-2}"
    border: "1px solid #D5DAE2"
    rounded: "{rounded.sm}"
    height: "38px"
    padding: "0 14px"
  button-ink:
    backgroundColor: "{colors.ink}"
    textColor: "#FFFFFF"
    rounded: "{rounded.sm}"
    height: "38px"
    padding: "0 14px"
  filter-segmented:
    backgroundColor: "{colors.surface-3}"
    textColor: "#4A5565"
    rounded: "{rounded.md}"
    padding: "3px"
  filter-segmented-active:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.sm}"
    shadow: "0 1px 2px rgba(11,18,32,.1)"
  chip:
    backgroundColor: "{colors.surface-3}"
    textColor: "{colors.ink-2}"
    rounded: "{rounded.pill}"
    height: "24px"
    padding: "0 9px"
  chip-outline:
    backgroundColor: "{colors.surface}"
    textColor: "#344054"
    border: "1px solid {colors.line}"
    rounded: "{rounded.pill}"
    height: "26px"
  status-eligible:
    backgroundColor: "{colors.ok-bg}"
    textColor: "{colors.ok}"
  status-observed:
    backgroundColor: "{colors.warn-bg}"
    textColor: "{colors.warn}"
  status-hold:
    backgroundColor: "{colors.hold-bg}"
    textColor: "{colors.hold}"
  status-duplicate:
    backgroundColor: "{colors.dup-bg}"
    textColor: "{colors.dup}"
  status-rejected:
    backgroundColor: "{colors.err-bg}"
    textColor: "{colors.err}"
  quick-bar:
    backgroundColor: "#E8ECF1"
    height: "6px"
    rounded: "3px"
    fill: "#12A16B"
    fillWarn: "#D98A1B"
    fillHold: "transparent, borde discontinuo {colors.hold}"
  table-head-cell:
    backgroundColor: "{colors.surface-2}"
    textColor: "{colors.muted}"
    borderBottom: "1px solid {colors.line}"
    padding: "10px 16px"
  table-cell:
    borderBottom: "1px solid {colors.line-soft}"
    padding: "12px 14px"
  row-selected:
    backgroundColor: "#F4F7FF"
    accent: "filete interior izquierdo de 3px en {colors.action}"
  inspector:
    position: "sticky a 84px desde el borde superior"
    rounded: "{rounded.card}"
  method-icon:
    backgroundColor: "{colors.action-soft}"
    textColor: "{colors.action}"
    rounded: "9px"
    size: "30px"
---

# Sistema visual — Quote Evaluator (rediseño diciembre 2026)

El reporte HTML (`src/quote_evaluator/reporter.py`) y la demo (`docs/index.html`) comparten este
sistema. El archivo es la referencia del diseño; el generador no depende de él en tiempo de ejecución.

## Estructura de la página

1. **Cabecera** clara y fija: marca (cuadrado tinta con rayo), chip `Caso ficticio` (solo en la demo),
   navegación segmentada (Evaluación · Fuentes · Audit JSON) y acciones (Exportar CSV · Imprimir dossier).
2. **Encabezado de solicitud** dentro del panel: `SOLICITUD · {rfq_id}`, `h1` con el título de la RFQ y
   chips con el requisito mínimo, la tasa, la fecha de generación y la versión de reglas.
3. **Hero** de dos columnas: veredicto (kicker con punto de color, oferta y proveedor, precio en mono 34px,
   chips de plazo/garantía, una frase de decisión y los botones primario y secundario) y
   **comparación rápida** (una fila por oferta: badge, motivo, barra proporcional al precio normalizado
   y precio; barra discontinua cuando la oferta está retenida). Al pie, la nota del asterisco.
4. **Cuatro tarjetas KPI** (`button.kpi.card`): ahorro en aclaración, ofertas únicas, pendientes HITL y
   costo unitario base. Cada una lleva a la oferta o a la sección correspondiente.
5. **Cuadro comparativo** en tarjeta: encabezado con título, subtítulo y filtros segmentados; tabla con
   columna de oferta (placa de ranking + botón `.offer-btn`), estado, potencia, precio, delta/plazo y
   tira de reglas D·C·M·P; leyenda al pie. En móvil se sustituye por tarjetas `.m-card`.
6. **Cola de aprobación humana** con barra de progreso y chip de pendientes, que se actualiza al marcar
   cada acción.
7. **Tres tarjetas de método**: potencia ISO 8528-1, normalización cambiaria (usa `exchange_rate_note`)
   y deduplicación/trazabilidad.
8. **Inspector de evidencia** fijo a la derecha (drawer en pantallas ≤1120px): kicker `Inspeccionando`,
   título con chip de estado, caja tenue con archivo y SHA-256, y pestañas Reglas y citas · Documento
   fuente · Borrador HITL.

## Reglas que el generador respeta

- Nada del caso ficticio está escrito en la plantilla: RFQ, ofertas, estados, textos y la nota de tasa se
  derivan de `EvaluationResult`.
- Las vistas siguen la semántica WAI-ARIA (`role="tablist"`, `role="tab"`, `role="tabpanel"`), los
  filtros usan `aria-pressed` y las ofertas mantienen `data-offer` en el orden de prioridad de decisión.
- La impresión oculta navegación, filtros e inspector y añade el anexo de auditoría con el resumen completo.
