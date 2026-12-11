# Reporte comparativo de cotizaciones — SOL-GEN-FICTICIO-001

> **Resumen:** La oferta A es la mejor opción completa y verificable hoy (USD 185.000, 21 días, garantía de 12 meses). La oferta C cumple la potencia (USD 187.000, 35 días), pero falta confirmar: garantía. La oferta B (1.500 kVA PRP, USD 160.000, 14 días) no es comparable hasta que el proveedor confirme la potencia en kW COP; si cumple el requisito, podría cambiar el ranking. La oferta A2 se excluyó por ser duplicado de A. La adjudicación final la decide una persona: este sistema no envía correos ni adjudica.

- **Requisito:** al menos 1.200 kW COP
- **Tipo de cambio:** Tipo de cambio ficticio entregado en el enunciado (1 EUR = 1,10 USD).
- **Cotizaciones recibidas / únicas:** 4 / 3
- **Motor de reglas:** `v2026.12.1` · **Extracción:** `deterministic` (llamadas LLM: 0, caché: 0, costo: USD 0.000000)
- **Generado (UTC):** 2026-12-11T11:39:42+00:00

## 1. Cuadro comparativo

| Rank | Oferta | Estado | Potencia reportada | Comparable | Precio (USD) | USD/kW COP* | Entrega | Garantía | Observaciones |
|:---:|:---:|:---|:---|:---|---:|---:|---:|:---|:---|
| #1 | **A** | Elegible | 1.200 kW COP | 1.200 kW COP | USD 185.000 | USD 154,17 | 21 días | 12 meses | Completa |
| — | **A2** | Duplicado | 1.200 kW COP | — | — | — | 21 días | 12 meses | Duplicado de A |
| — | **B** | Retenida: potencia no comparable | 1.500 kVA PRP | No comparable | USD 160.000 | — | 14 días | No informada | Solicitar potencia COP en kW; Falta garantía (no informada) |
| #2 | **C** | Observada: faltan datos | 1.250 kW COP | 1.250 kW COP | USD 187.000 (EUR 170.000 × 1,10) | USD 149,60 | 35 días | Declarada "no indicada" | Falta garantía (declarada "no indicada") |

\* USD/kW COP es informativo (solo ofertas comparables); el ranking prioriza ofertas completas, luego menor precio total y menor plazo.

## 2. Registro de decisiones y trazabilidad

### Oferta A — Elegible (rank #1)
- **Decisión:** Cumple potencia (1.200 kW COP) y está completa; precio normalizado USD 185.000, entrega 21 días, garantía 12 meses.
- **Archivo:** `oferta_A.txt` · sha256 `1d1ba01565057caf…`
- **Reglas evaluadas:**
  - `R-DUP-001` **[PASS]** — Oferta única verificada (sha256=1d1ba0156505).
  - `R-CMP-001` **[PASS]** — Todos los campos requeridos están presentes.
  - `R-CUR-001` **[PASS]** — USD 185.000 × 1,00 = USD 185.000.
  - `R-PWR-001` **[PASS]** — 1.200 ≥ 1.200 kW COP.
- **Fuente de cada dato:**
  - `power` ← `oferta_A.txt:L4` «Potencia nominal: 1.200 kW COP»
  - `price` ← `oferta_A.txt:L5` «Precio total: USD 185.000»
  - `delivery_days` ← `oferta_A.txt:L6` «Plazo de entrega: 21 dias»
  - `warranty_months` ← `oferta_A.txt:L7` «Garantia: 12 meses»

### Oferta A2 — Duplicado
- **Decisión:** Duplicado de la oferta A (documento idéntico byte a byte (mismo SHA-256 de archivo)). Se excluye de la comparación para no contarla dos veces; se conserva en auditoría.
- **Archivo:** `oferta_A2.txt` · sha256 `1d1ba01565057caf…`
- **Reglas evaluadas:**
  - `R-DUP-001` **[FAIL]** — Duplicado de la oferta A: documento idéntico byte a byte (mismo SHA-256 de archivo) (sha256=1d1ba0156505).
- **Fuente de cada dato:**
  - `power` ← `oferta_A2.txt:L4` «Potencia nominal: 1.200 kW COP»
  - `price` ← `oferta_A2.txt:L5` «Precio total: USD 185.000»
  - `delivery_days` ← `oferta_A2.txt:L6` «Plazo de entrega: 21 dias»
  - `warranty_months` ← `oferta_A2.txt:L7` «Garantia: 12 meses»

### Oferta B — Retenida: potencia no comparable
- **Decisión:** Retenida: reporta 1.500 kVA PRP y la RFQ exige ≥ 1.200 kW COP. No se asume factor de potencia ni equivalencia de régimen; se solicita al proveedor la potencia COP en kW.
- **Archivo:** `oferta_B.txt` · sha256 `0c096e3feeaa0bd0…`
- **Reglas evaluadas:**
  - `R-DUP-001` **[PASS]** — Oferta única verificada (sha256=0c096e3feeaa).
  - `R-CMP-001` **[WARN]** — Faltantes detectados: garantía (ABSENT).
  - `R-CUR-001` **[PASS]** — USD 160.000 × 1,00 = USD 160.000.
  - `R-PWR-001` **[HOLD]** — No comparable: unidad kVA ≠ kW (kVA→kW requiere factor de potencia no declarado); régimen PRP ≠ COP (ISO 8528-1 define regímenes distintos; sin conversión sin datos del fabricante).
- **Fuente de cada dato:**
  - `power` ← `oferta_B.txt:L4` «Potencia nominal: 1.500 kVA PRP»
  - `price` ← `oferta_B.txt:L5` «Precio total: USD 160.000»
  - `delivery_days` ← `oferta_B.txt:L6` «Plazo de entrega: 14 dias»

### Oferta C — Observada: faltan datos (rank #2)
- **Decisión:** Cumple potencia (1.250 kW COP); precio normalizado USD 187.000. Queda observada hasta completar: garantía.
- **Archivo:** `oferta_C.txt` · sha256 `763315f5bdcd1b78…`
- **Reglas evaluadas:**
  - `R-DUP-001` **[PASS]** — Oferta única verificada (sha256=763315f5bdcd).
  - `R-CMP-001` **[WARN]** — Faltantes detectados: garantía (DECLARED_NOT_INDICATED).
  - `R-CUR-001` **[PASS]** — EUR 170.000 × 1,10 = USD 187.000.
  - `R-PWR-001` **[PASS]** — 1.250 ≥ 1.200 kW COP.
- **Fuente de cada dato:**
  - `power` ← `oferta_C.txt:L4` «Potencia nominal: 1.250 kW COP»
  - `price` ← `oferta_C.txt:L5` «Precio total: EUR 170.000»
  - `delivery_days` ← `oferta_C.txt:L6` «Plazo de entrega: 35 dias»
  - `faltante:warranty_months` ← `oferta_C.txt:L7` «Garantia: garantia no indicada»

## 3. Cola de gobernanza (acciones en estado `PENDING_HUMAN_APPROVAL`)

- **`GOV-TEC-B`** (Ingeniería · `PENDING_HUMAN_APPROVAL`): Revisar y aprobar envío del borrador BORRADOR-SOL-GEN-FICTICIO-001-B a Proveedor B para aclarar potencia en kW COP (reportó 1.500 kVA PRP) y validar ficha técnica ISO 8528-1.
- **`GOV-COM-C`** (Compras · `PENDING_HUMAN_APPROVAL`): Revisar y aprobar envío del borrador BORRADOR-SOL-GEN-FICTICIO-001-C a Proveedor C para confirmar dato faltante (garantía) antes de habilitarla para adjudicación.
- **`GOV-DEC-A`** (Ingeniería y Compras · `PENDING_HUMAN_APPROVAL`): Decidir si adjudicar a la oferta A (USD 185.000, 21 días) o esperar la aclaración técnica de las ofertas retenidas/observadas.

## 4. Borradores de consulta (NO enviados — requieren aprobación humana)

- **Proveedor B** (oferta B): `borradores_proveedores/consulta_proveedor_B.eml`
  - Su oferta indica 1.500 kVA PRP. Para compararla con el requisito (al menos 1.200 kW en régimen COP, según ISO 8528-1), ¿podrían indicar la potencia continua (COP) en kW del equipo ofertado, el factor de potencia nominal del alternador y adjuntar la ficha técnica del fabricante con sus regímenes de potencia?
  - La cotización no incluye información de garantía. ¿Podrían indicar su plazo (en meses y/u horas de operación) y su cobertura?
- **Proveedor C** (oferta C): `borradores_proveedores/consulta_proveedor_C.eml`
  - La cotización señala la garantía como "no indicada". ¿Podrían confirmar su plazo (en meses y/u horas de operación) y su cobertura?
