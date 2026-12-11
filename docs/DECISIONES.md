# Decisiones de Arquitectura: Seguridad, Errores, Costos y Gobernanza

Este documento resume las decisiones técnicas tomadas para el prototipo de evaluación de cotizaciones (`quote-evaluator`) y cómo se extenderían a un entorno productivo real con correos y PDFs de proveedores.

---

## 1. Principio rector: separar extracción difusa de reglas determinísticas

Los LLMs son útiles para leer documentos no estructurados (correos largos, PDFs de fabricantes, tablas variadas), pero **no deben decidir aritmética, conversiones de moneda ni equivalencias técnicas**.

```text
[Documentos fuente]
      │
      ▼
  Extracción (determinística por defecto / LLM opcional con cita verificada)
      │  -> cada campo lleva {archivo, línea, cita literal, sha256}
      ▼
  Motor de Reglas Determinístico (Python + Pydantic + Decimal)
      │  -> duplicados (SHA-256)
      │  -> completitud (ausente vs declarado "no indicado")
      │  -> moneda (fail-closed)
      │  -> potencia (prohibido asumir kVA->kW o PRP->COP)
      │  -> ranking y recomendación
      ▼
  Salidas Auditables + Borradores Aislados (Human-in-the-Loop, sin envío)
```

---

## 2. Seguridad

| Riesgo | Control implementado en este prototipo | Extensión en producción |
|---|---|---|
| **Filtración de credenciales o datos reales** | Sin credenciales en código ni historial; `.env` excluido en `.gitignore`; `.env.example` vacío; datos 100 % ficticios. En errores de red hacia el LLM nunca se loguea `LLM_API_KEY`. | Secret Manager (Vault / AWS Secrets / Key Vault), rotación automática y escaneo de secretos en CI. |
| **Envío accidental de correos a proveedores** | No existe cliente SMTP ni API de envío. `RFQConfig.send_emails_enabled` es `false` por defecto y si se fuerza a `true`, `build_supplier_drafts` lanza `PermissionError`. Los archivos `.eml` llevan cabecera `X-Unsent: 1` y destinatario en blanco (`[completar destinatario]`). | Integración solo contra endpoint de **borradores** (Gmail/Graph API `drafts.create`), jamás `messages.send`, con aprobación explícita de compras. |
| **Filtración comercial entre competidores** | Cada proveedor recibe un borrador independiente con **solo sus propias observaciones** (sin precios, nombres de otros proveedores ni rutas de archivos internos). Verificado por tests automatizados. | Pruebas de regresión y revisión de DLP sobre cada borrador saliente. |
| **Prompt injection en cotizaciones (modo LLM)** | El texto del documento se sanitiza (remoción de caracteres de control) y se encapsula como dato no confiable dentro de `<quote_doc>`. Además, cada extracción del LLM pasa verificación cruzada estricta (`_verify_citation`): la cita (`raw_excerpt`) debe existir literalmente en la `line_number` indicada y contener **tanto el número como la unidad, el régimen y la moneda** (evitando que el modelo cambie `kVA PRP` por `kW COP` manteniendo el número). | Clasificador previo de inyección, sandboxing del extractor sin herramientas/permisos de red hacia sistemas internos, y verificación contra OCR/bounding boxes en PDFs. |
| **Simulación sin efectos secundarios** | El CLI incorpora `--dry-run` para ejecutar extracción, reglas y borradores en memoria sin escribir archivos en disco. | Mismo patrón de *simulation-by-default* antes de mutar ERP/CRM o crear borradores en correo corporativo. |
| **Inyección de fórmulas en exportación CSV** | `_safe_csv_cell` antepone `'` a cualquier celda que inicie con `=`, `+`, `-` o `@` antes de escribir `comparativo.csv` (UTF-8 con BOM). | Sanitización equivalente en exportadores Excel/ERP. |

---

## 3. Manejo de Errores (Enfoque *Fail-Closed*)

Ante ambigüedad o falla, el sistema **nunca completa datos faltantes ni inventa conversiones**:

1. **Equivalencias de potencia prohibidas (`R-PWR-001` → `HOLD_TECHNICAL_AMBIGUITY`):**
   * En grupos electrógenos (norma **ISO 8528-1**), `PRP` (*Prime Rated Power*) y `COP` (*Continuous Operating Power*) son regímenes distintos, y `kVA` (potencia aparente) no equivale a `kW` (potencia activa) sin conocer el factor de potencia real del alternador.
   * Por eso la oferta **B (`1.500 kVA PRP`)** no se multiplica por `0,8` ni se da por válida; queda retenida y dispara una aclaración técnica al proveedor solicitando potencia `COP` en `kW`, factor de potencia y ficha técnica.
2. **Duplicados sin falsos positivos (`R-DUP-001`):**
   * `EXACT_DOCUMENT`: descarta copias idénticas byte a byte (`A2` = `A`).
   * `SAME_CONTENT`: descarta reenvíos con distinto formato si comparten proveedor o código de cotización.
   * Si dos proveedores distintos coinciden en especificaciones y precio, **no** descarta a ninguno: emite una advertencia `WARN` para revisión humana.
3. **Moneda sin tasa declarada (`R-CUR-001` → `BLOCKED_ERROR`):**
   * Si llega una moneda fuera de `request_config.json` (ej. `BRL`), el sistema bloquea la oferta en lugar de consultar una tasa no auditada o asumir `1:1`.
4. **Aislamiento de fallos por documento (`R-EXT-001`):**
   * Un archivo corrupto o ilegible no detiene la evaluación del resto del lote; queda registrado como `BLOCKED_ERROR` con advertencia explícita y el CLI retorna código de salida `2` para escalar a un supervisor humano.
5. **Precisión numérica y formato de entrada:**
   * Todos los cálculos de moneda, tasas y `USD/kW` usan `decimal.Decimal` (nunca `float`). El extractor determinístico soporta tanto fichas `Clave: valor` como prosa libre/correos (`EUR 170.000` o `170.000 EUR`).
6. **Fallback controlado en modo LLM:**
   * Si el LLM devuelve una cita o unidad alucinada (por ejemplo, intenta convertir `1.500 kVA PRP` en `1.200 kW COP` o `1.500 kW COP`), `_verify_citation` rechaza la salida y el pipeline cae de forma auditable al extractor determinístico (o aborta con `--no-fallback`).

---

## 4. Costos

* **Costo actual sobre el caso ficticio:** **USD 0,00** (el modo por defecto es 100 % determinístico en Python).
* **Por qué no usar un LLM en todo el flujo:**
  * Deduplicación, normalización de moneda, reglas de potencia, cálculo de `USD/kW`, reportes y redacción de borradores son determinísticos: cuestan **USD 0,00**, tardan **< 0,1 s** y son 100 % reproducibles.
* **Caché real por `document_sha256` en modo LLM:**
  * Implementado en `extract_quotes_from_dir`: sobre las 4 cotizaciones del caso (`A`, `A2`, `B`, `C`), el modo `llm` ejecuta **3 llamadas y 1 acierto de caché** (`A2` reutiliza la extracción de `A` a costo **USD 0,00**, verificado por test unitario).
  * Con un modelo ligero (`gpt-4o-mini` / `flash`, `temperature=0`, `max_tokens=600`), el gasto ronda ~USD 0,0005 por cotización única (~USD 0,50 por 1.000 cotizaciones). Cada ejecución registra `llm_calls_made`, `llm_cache_hits` y `estimated_total_llm_cost_usd` en `audit_log.json`.

---

## 5. Gobernanza de Reglas (estado `PENDING_HUMAN_APPROVAL`)

* **Reglas versionadas y trazables:** Cada validación emite un registro estructurado `RuleCheck(rule_id, outcome, detail)` (`R-DUP-001`, `R-CMP-001`, `R-CUR-001`, `R-PWR-001`) bajo `rules_version` en `audit_log.json`.
* **Cola de acciones "por aprobar":** Cada excepción o decisión crítica genera una entrada `GovernanceAction` con `status: "PENDING_HUMAN_APPROVAL"` y responsable (`Ingeniería`, `Compras` o ambos), separando el análisis automatizado de la decisión humana final.
* **Evolución en producción:** Las reglas (campos requeridos, tasas oficiales por fecha, unidades/regímenes aceptados) viven desacopladas en configuración versionada (`request_config.json`), no hardcodeadas en prompts. Cualquier nueva regla propuesta a partir de excepciones en campo queda en estado "por aprobar" hasta validación humana.
