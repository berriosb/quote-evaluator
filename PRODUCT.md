# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

- **Primarios:** Equipos de ingeniería de planta y compras industriales que evalúan cotizaciones técnicas de equipos de alta potencia (p. ej. generadores eléctricos ≥ 1.200 kW COP) en licitaciones de 3 a 20 ofertas para decidir adjudicación o emitir solicitudes de aclaración vinculantes a proveedores.
- **Secundarios:** Evaluadores técnicos o revisores externos que inspeccionan el caso demostrativo publicado en Vercel; su contexto (aviso de caso ficticio y enlace al repositorio) debe mantenerse discreto en el pie de página sin interferir en la experiencia operativa principal.

## Product Purpose

Evaluar, comparar y auditar cotizaciones de equipos industriales de forma determinística y trazable para responder dos decisiones críticas: qué oferta es adjudicable hoy con respaldo verificable y qué aclaraciones técnicas o comerciales se deben solicitar antes de avanzar — manteniendo control humano obligatorio (Human-in-the-Loop) sobre toda comunicación externa.

El éxito se mide porque un comprador o ingeniero puede identificar en segundos la oferta recomendada, el diferencial económico en juego en ofertas retenidas u observadas, verificar la cita literal exacta en el documento del proveedor y preparar/exportar borradores aislados sin pérdida de contexto ni riesgo de error comercial.

## Positioning

Separa estrictamente la extracción con trazabilidad a fuente (`file_name:line_number`, extracto literal y `SHA-256`) de un motor determinístico de reglas bajo norma **ISO 8528-1** y aritmética exacta (`Decimal`). A diferencia de comparadores genéricos o resúmenes con IA que interpolan unidades, el sistema opera *fail-closed*: jamás convierte `kVA PRP` a `kW COP` ni asume factor de potencia, deduplica documentos byte a byte y por contenido, y genera borradores `.eml` aislados por proveedor con envío automático bloqueado por diseño.

## Operating Context

- **Entorno principal:** Oficina de compras e ingeniería en escritorio (desktop) revisando licitaciones de 3 a 20 ofertas.
- **Uso complementario:** Consulta ocasional en móvil sin bloqueo ni recorte de datos críticos, exportación de cuadro comparativo en CSV para hojas de cálculo de compras y salida imprimible/PDF como dossier firmable de adjudicación.
- **Ritual de trabajo:**
  1. Revisar el veredicto preliminar y comparar ofertas ordenadas por prioridad de decisión.
  2. Inspeccionar en paralelo (mediante un inspector lateral contextual tipo *split-pane* / *drawer* junto a la tabla comparativa) las reglas evaluadas, las líneas citadas del documento original y el borrador de aclaración correspondiente.
  3. Revisar la cola de gobernanza (`PENDING_HUMAN_APPROVAL`), completar destinatario/firma en borradores HITL y descargar `.eml` o `audit_log.json` / `comparativo.csv` para respaldo.

## Capabilities and Constraints

- **Arquitectura de salida:** Un único archivo HTML autocontenido generado por `src/quote_evaluator/reporter.py` (sin backend, sin React ni proceso de build JS, sin `node_modules`). Debe funcionar tanto abierto localmente vía `file://` como desplegado estáticamente en Vercel (`docs/index.html` con `outputDirectory: docs`).
- **Idioma:** Español operativo natural en toda la interfaz (mapeando campos y estados internos mediante `FIELD_LABELS_ES` y etiquetas legibles en español; los identificadores técnicos como `R-PWR-001`, `SHA-256` o `audit_log.json` se muestran con contexto claro).
- **Integridad de datos en producción:** Ningún texto explicativo del caso ficticio (`1.500 kVA PRP`, `A2`, `"Tasa ficticia"`) puede quedar hardcodeado en el generador HTML; toda nota técnica y resumen debe derivarse dinámicamente de `result.decisions` y `result.rfq`.
- **Encuadre de demo:** El aviso de caso demostrativo y el enlace a GitHub viven únicamente de forma discreta en el pie de página (activables por bandera o contexto de demo, sin ocupar jerarquía en el encabezado ni en los indicadores clave).
- **Política HITL y seguridad:** `send_emails_enabled` es `false` por defecto; no existe envío SMTP. Cada borrador `.eml` se genera aislado por proveedor sin exponer precios ni nombres de competidores, con campos editables en la UI para destinatario y firma y prevención ante corchetes sin completar.
- **Cálculo y trazabilidad:** Aritmética `Decimal` exacta para tasas FX y `USD/kW COP`, preservando visibilidad de conversión original (p. ej. `EUR 170.000 × 1,10`), citas literales por línea y hashes `SHA-256` copiables.

## Brand Commitments

- **Nombre del producto:** Quote Evaluator.
- **Voz:** Técnica, sobria, precisa y auditable (ingeniería industrial y compras corporativas en español); sin lenguaje promocional SaaS ni jerga de desarrollador en primer plano.
- **Compromiso de rediseño:** Reemplazar por completo la estética anterior (fondo beige genérico, borde lateral decorativo, sopa de píldoras y apariencia de demo técnica) por una mesa de decisión industrial creíble y limpia.

## Evidence on Hand

- **Caso demostrativo ficticio verificado:** `data/CASO_ENUNCIADO.txt`, `data/request_config.json` (`SOL-GEN-FICTICIO-001`, generador eléctrico ≥ 1.200 kW COP, tasa `1 EUR = 1,10 USD`) y `data/quotes/oferta_{A,A2,B,C}.txt` (Oferta A elegible `#1` USD 185.000 / 21 días / 12 meses; Oferta C observada `#2` USD 187.000 desde EUR 170.000 sin garantía; Oferta B retenida USD 160.000 / 14 días por `1.500 kVA PRP` y sin garantía; Oferta A2 duplicado exacto SHA-256 de A).
- **Documentación y artefactos reales:** `docs/DECISIONES.md` (seguridad, errores fail-closed, costos y gobernanza), `examples/sample_output/` (Markdown, JSON, CSV y `.eml`) y suite automatizada en `tests/test_evaluator.py`.
- **Ausencias que no deben fabricarse:** No hay clientes reales, testimonios, métricas de uso productivo ni credenciales reales.

## Product Principles

1. **Fail-closed y honestidad técnica:** Ante ambigüedad normativa (ISO 8528-1), falta de tasa o dato ausente, retener y exponer el motivo exacto; jamás fabricar equivalencias ni ocultar incertidumbres.
2. **Evidencia al lado de la decisión:** Toda fila del cuadro comparativo conecta directamente con sus reglas evaluadas, líneas fuente literales y borrador de proveedor dentro del mismo flujo de trabajo, sin obligar a saltar a ciegas entre pestañas.
3. **Aislamiento comercial y control humano explícito:** Ninguna comunicación sale automáticamente y ningún proveedor ve datos de otro; la UI guía la revisión humana antes de exportar un `.eml`.
4. **Prioridad operativa sobre telemetría técnica:** Lo que lidera la pantalla es la decisión de adjudicación (mejor oferta hoy, ahorro en riesgo, acciones pendientes), no métricas internas del motor de extracción ni enlaces de portafolio.

## Accessibility & Inclusion

- Cumplimiento WCAG 2.1 AA en contraste de texto, estados y líneas citadas (sin depender solo del color).
- Operación completa por teclado (filas comparativas, inspector lateral, filtros, pestañas WAI-ARIA y `:focus-visible`), objetivos táctiles adecuados en consulta móvil y hoja de estilos `@media print` legible para archivo y firma.
