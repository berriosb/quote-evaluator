# Quote Evaluator

> **Aviso:** Ejercicio técnico preliminar elaborado con el caso ficticio de evaluación técnica de cotizaciones de generadores. No contiene datos reales ni credenciales, y no está autorizado para uso productivo sin acuerdo previo.

Evaluador auditable de cotizaciones de generadores eléctricos industriales que combina **extracción con trazabilidad a la fuente**, **motor de reglas determinístico** (sin alucinaciones ni equivalencias implícitas de potencia), **registro de decisiones** y **borradores de consulta aislados por proveedor bajo control humano (Human-in-the-Loop, sin envío)**.

---

## 1. Cobertura de requisitos del caso ficticio

Caso evaluado ([`data/CASO_ENUNCIADO.txt`](data/CASO_ENUNCIADO.txt)): solicitud de generador de al menos **1.200 kW COP**, tasa ficticia **1 EUR = 1,10 USD**, ofertas `A`, `B`, `C` y `A2` (copia exacta de `A`).

| Requisito solicitado | Implementación | Evidencia / salida |
|---|---|---|
| Extraer datos con referencia a la fuente | Cada campo guarda `file_name`, `line_number`, `raw_excerpt` y `document_sha256`. | `output/audit_log.json`, `output/reporte_comparativo.md` |
| Detectar duplicados | Doble nivel: hash SHA-256 de documento (`A2` = copia byte a byte de `A`) y hash canónico de contenido (mismos datos en distinto formato). | `A2` -> `DUPLICATE` (`EXACT_DOCUMENT` de `A`), excluida del ranking |
| Detectar faltantes | Distingue dato ausente (`ABSENT` en `B`) de dato declarado explícitamente faltante (`DECLARED_NOT_INDICATED` en `C`, con cita a línea 7). | `B` y `C` observadas por garantía |
| Comparar sin asumir equivalencias de potencia | Regla ISO 8528-1 fail-closed: **no** convierte `1.500 kVA PRP` a `kW COP` ni asume factor de potencia `0,8`. Normaliza `EUR 170.000 × 1,10 = USD 187.000` con `Decimal`. | `B` -> `HOLD_TECHNICAL_AMBIGUITY`; `A` #1 (`USD 185.000`), `C` #2 (`USD 187.000`) |
| Registrar decisiones | Log estructurado con reglas evaluadas, razón legible, hashes y citas. | `output/audit_log.json` |
| Generar reporte | Reporte comparativo en **Markdown**, **HTML autocontenido** y **CSV** para compras. | `output/reporte_comparativo.{md,html}`, `output/comparativo.csv` |
| Generar borrador de consulta al proveedor (sin enviar) | Un borrador independiente por proveedor (`B` y `C`) en `.md` y `.eml` (`X-Unsent: 1`), sin filtrar precios ni nombres entre competidores y con envío bloqueado por política. | `output/borradores_proveedores/consulta_proveedor_{B,C}.{md,eml}` |
| Seguridad, errores y costos | Documentado y cubierto con pruebas automatizadas. | [`docs/DECISIONES.md`](docs/DECISIONES.md) y `tests/test_evaluator.py` |

---

## 2. Resultado y demo visual

| Rank | Oferta | Estado | Potencia reportada | Comparable | Precio (USD) | USD/kW COP* | Entrega | Garantía | Observaciones |
|:---:|:---:|:---|:---|:---|---:|---:|---:|:---|:---|
| **#1** | **A** | Elegible | `1.200 kW COP` | `1.200 kW COP` | **USD 185.000** | USD 154,17 | 21 días | 12 meses | Completa |
| **#2** | **C** | Observada: faltan datos | `1.250 kW COP` | `1.250 kW COP` | **USD 187.000** *(EUR 170.000 × 1,10)* | USD 149,60 | 35 días | Declarada "no indicada" | Falta garantía |
| — | **B** | Retenida: potencia no comparable | `1.500 kVA PRP` | No comparable | USD 160.000 | — | 14 días | No informada | Solicitar potencia COP en kW y garantía |
| — | **A2** | Duplicado | `1.200 kW COP` | — | — | — | 21 días | 12 meses | Duplicado exacto de A |

*\* `USD/kW COP` es informativo (solo para ofertas comparables). El ranking prioriza ofertas completas, luego menor precio total y menor plazo. Si `B` confirma potencia `COP >= 1.200 kW` y garantía, puede reevaluarse y cambiar el ranking.*

### Vista previa y salidas navegables (sin instalar nada)

* **Demo web interactiva (lista para Vercel / GitHub Pages):** [`docs/index.html`](docs/index.html) (pestañas de comparativo con filtros, auditoría con citas a fuente, borradores HITL con copiar/descargar `.eml` y visor de `audit_log.json`).
* **Salidas de ejemplo generadas sobre el caso ficticio:**
  * [`examples/sample_output/reporte_comparativo.md`](examples/sample_output/reporte_comparativo.md)
  * [`examples/sample_output/audit_log.json`](examples/sample_output/audit_log.json)
  * [`examples/sample_output/comparativo.csv`](examples/sample_output/comparativo.csv)
  * [`examples/sample_output/borradores_proveedores/consulta_proveedor_B.md`](examples/sample_output/borradores_proveedores/consulta_proveedor_B.md) (`.eml` incluido, **sin enviar**)
  * [`examples/sample_output/borradores_proveedores/consulta_proveedor_C.md`](examples/sample_output/borradores_proveedores/consulta_proveedor_C.md) (`.eml` incluido, **sin enviar**)

![Vista previa del reporte HTML interactivo](docs/reporte_html.png)

> **Despliegue estático en 1 clic (Vercel):** el repositorio incluye [`vercel.json`](vercel.json) apuntando a `docs/` (sin backend, sin secretos ni `node_modules`). Basta importar el repositorio en Vercel y pulsar **Deploy**.

---

## 3. Instrucciones de ejecución (demo rápida)

Requiere **Python >= 3.11** (sin API keys ni servicios externos para el modo por defecto).

```bash
# 1. Crear entorno e instalar paquete y dependencias de prueba
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# 2. Simulación sin escribir en disco (dry-run) o ejecución completa (costo USD 0,00)
quote-eval run --dry-run
quote-eval run --quotes data/quotes --config data/request_config.json --out output

# 3. Ejecutar la suite de pruebas (29 tests)
pytest -v
```

### Salida del comando `quote-eval run`

```json
{
  "rfq_id": "SOL-GEN-FICTICIO-001",
  "rules_version": "2026.12.1",
  "dry_run": false,
  "recibidas": 4,
  "unicas": 3,
  "llm_calls": 0,
  "llm_cache_hits": 0,
  "resumen": "La oferta A es la mejor opción completa y verificable hoy (USD 185.000, 21 días, garantía de 12 meses). La oferta C cumple la potencia (USD 187.000, 35 días), pero falta confirmar: garantía. La oferta B (1.500 kVA PRP, USD 160.000, 14 días) no es comparable hasta que el proveedor confirme la potencia en kW COP; si cumple el requisito, podría cambiar el ranking. La oferta A2 se excluyó por ser duplicado de A. La adjudicación final la decide una persona: este sistema no envía correos ni adjudica.",
  "por_aprobar": [
    "GOV-TEC-B (Ingeniería)",
    "GOV-COM-C (Compras)",
    "GOV-DEC-A (Ingeniería y Compras)"
  ],
  "borradores_no_enviados": [
    "BORRADOR-SOL-GEN-FICTICIO-001-B",
    "BORRADOR-SOL-GEN-FICTICIO-001-C"
  ]
}
```

### Modo opcional asistido por LLM (documentos no estructurados)

El extractor soporta tanto fichas `Clave: valor` como prosa libre/correos en modo determinístico, y además un modo opcional con cualquier endpoint compatible con OpenAI Chat Completions:

```bash
cp .env.example .env
# Completar LLM_API_KEY en .env (nunca commitear .env) y cargarlo en la sesión:
set -a && source .env && set +a
QUOTE_EXTRACTOR_MODE=llm quote-eval run
```

Incluso en modo `llm`:
* Los documentos duplicados (como `A2`) se resuelven desde la **caché por `document_sha256`** sin volver a llamar al LLM (`3` llamadas en lugar de `4`, costo extra **USD 0,00**).
* Cada valor extraído exige cita literal verificada en la línea fuente con **número, unidad, régimen y moneda exactos** (`_verify_citation`), bloqueando alucinaciones como convertir `1.500 kVA PRP` en `1.500 kW COP` o `1.200 kW COP`.
* Todas las reglas de negocio siguen ejecutándose de forma determinística en Python.

---

## 4. Estructura del proyecto

```text
quote-evaluator/
├── .github/workflows/
│   └── ci.yml                      # CI en GitHub Actions (compileall + pytest en Python 3.11 y 3.12)
├── data/
│   ├── CASO_ENUNCIADO.txt          # Transcripción literal del caso ficticio
│   ├── request_config.json         # Requisito (>= 1.200 kW COP), tasa y política HITL
│   └── quotes/                     # oferta_A.txt, oferta_A2.txt, oferta_B.txt, oferta_C.txt
├── src/quote_evaluator/
│   ├── __init__.py                 # Versión del paquete
│   ├── models.py                   # Esquemas Pydantic v2 (trazabilidad, RuleCheck, GovernanceAction)
│   ├── fmt.py                      # Formato numérico/monetario consistente (es-CL)
│   ├── extractor.py                # Extractor determinístico (KV + prosa) + modo LLM con caché y guardas
│   ├── rules.py                    # Reglas versionadas (R-DUP/CMP/CUR/PWR-001) y cola por aprobar
│   ├── drafts.py                   # Borradores aislados por proveedor (sin envío)
│   ├── reporter.py                 # Generadores JSON, Markdown, HTML interactivo, CSV (UTF-8 BOM) y .eml
│   ├── fonts/                      # Fuentes WOFF2 autoalojadas (Manrope y Fira Code) para uso offline/Vercel
│   └── cli.py                      # CLI `quote-eval run` (--dry-run, exit code 2 ante bloqueos)
├── tests/
│   └── test_evaluator.py           # 29 pruebas (caso completo, prosa, bordes, fuentes, caché y guardas LLM)
├── examples/
│   └── sample_output/              # Salidas reales generadas sobre el caso ficticio (navegables)
├── docs/
│   ├── index.html                  # Demo web interactiva autocontenida (Folio Cartográfico, lista para Vercel)
│   ├── fonts/                      # Fuentes WOFF2 servidas junto a index.html
│   ├── DECISIONES.md               # Seguridad, manejo de errores, costos y gobernanza
│   └── reporte_html.png            # Captura real del reporte HTML interactivo
├── output/                         # Generado al ejecutar `quote-eval run` (excluido en .gitignore)
├── vercel.json                     # Configuración estática cero-build para Vercel
├── .env.example
├── .gitignore
├── pyproject.toml
└── README.md
```

---

## 5. Decisiones de Seguridad, Errores y Costos (resumen)

Detalle completo en [`docs/DECISIONES.md`](docs/DECISIONES.md):

* **Seguridad:** cero credenciales ni datos reales; sin cliente de envío (`send_emails_enabled=false` forzado en código y `.eml` con `X-Unsent: 1`); modo `--dry-run` sin escritura en disco; borradores aislados por proveedor para evitar filtración comercial; delimitación `<quote_doc>` + verificación estricta de número/unidad/régimen/moneda contra prompt injection.
* **Errores (fail-closed):** no asume `kVA -> kW` ni `PRP -> COP`; no descarta falsamente a competidores distintos con igual precio; bloquea monedas sin tasa declarada; aísla archivos corruptos sin detener el lote; retorna código de salida `2` ante bloqueos; aritmética exacta con `Decimal`.
* **Costos:** el motor de reglas, deduplicación, reportes y borradores cuestan **USD 0,00**; en modo LLM la caché por `document_sha256` evita pagar dos veces por duplicados y registra llamadas, caché y costo estimado en `audit_log.json`.
