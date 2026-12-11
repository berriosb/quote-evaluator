from __future__ import annotations

import csv
import html
from email.message import EmailMessage
from pathlib import Path

from quote_evaluator.fmt import FIELD_LABELS_ES, es_num, usd
from quote_evaluator.models import DecisionRecord, EvaluationResult, QuoteStatus, RuleOutcome

_STATUS_INFO = {
    QuoteStatus.ELIGIBLE: ("Elegible", "#15803d", "#dcfce7"),
    QuoteStatus.OBSERVED_MISSING_DATA: ("Observada: faltan datos", "#b45309", "#fef3c7"),
    QuoteStatus.HOLD_TECHNICAL_AMBIGUITY: ("Retenida: potencia no comparable", "#b91c1c", "#fee2e2"),
    QuoteStatus.REJECTED_UNDER_SPEC: ("Rechazada: bajo requisito", "#991b1b", "#fee2e2"),
    QuoteStatus.DUPLICATE: ("Duplicado", "#475569", "#e2e8f0"),
    QuoteStatus.BLOCKED_ERROR: ("Bloqueada: error de datos", "#7f1d1d", "#fecaca"),
}

_OUTCOME_COLOR = {
    RuleOutcome.PASS: ("#15803d", "#dcfce7"),
    RuleOutcome.WARN: ("#b45309", "#fef3c7"),
    RuleOutcome.HOLD: ("#b91c1c", "#fee2e2"),
    RuleOutcome.FAIL: ("#991b1b", "#fee2e2"),
}

_MISSING_LABEL = {
    "ABSENT": "no informada",
    "DECLARED_NOT_INDICATED": 'declarada "no indicada"',
    "UNPARSEABLE": "ilegible",
}


def _price_cell(dec: DecisionRecord) -> str:
    text = usd(dec.normalized_price_usd)
    if dec.original_price_display and not dec.original_price_display.startswith("USD"):
        if dec.exchange_rate_applied is not None:
            text += f" ({dec.original_price_display} × {es_num(dec.exchange_rate_applied, 2)})"
        elif dec.status != QuoteStatus.DUPLICATE:
            text += f" ({dec.original_price_display}, sin tasa)"
    return text


def _warranty_cell(dec: DecisionRecord) -> str:
    if dec.warranty_months is not None:
        return f"{dec.warranty_months} meses"
    for m in dec.missing:
        if m.field == "warranty_months":
            return _MISSING_LABEL[m.kind.value].capitalize()
    return "—"


def _notes_cell(dec: DecisionRecord) -> str:
    if dec.duplicate_of:
        return f"Duplicado de {dec.duplicate_of}"
    if dec.status == QuoteStatus.BLOCKED_ERROR:
        return "Bloqueada: revisión humana requerida"
    if dec.status == QuoteStatus.REJECTED_UNDER_SPEC:
        return "Potencia bajo el mínimo requerido"
    notes = ["Solicitar potencia COP en kW"] if dec.status == QuoteStatus.HOLD_TECHNICAL_AMBIGUITY else []
    for m in dec.missing:
        if m.field != "power" or dec.status != QuoteStatus.HOLD_TECHNICAL_AMBIGUITY:
            notes.append(f"Falta {FIELD_LABELS_ES.get(m.field, m.field)} ({_MISSING_LABEL[m.kind.value]})")
    return "; ".join(notes) if notes else "Completa"


def _comparable_cell(dec: DecisionRecord) -> str:
    if dec.status == QuoteStatus.DUPLICATE:
        return "—"
    if dec.comparable_power_kw_cop is None:
        return "No comparable"
    return f"{es_num(dec.comparable_power_kw_cop)} kW COP"


def render_markdown_report(result: EvaluationResult) -> str:
    rfq = result.rfq
    out: list[str] = [
        f"# Reporte comparativo de cotizaciones — {rfq.rfq_id}",
        "",
        f"> **Resumen:** {result.recommendation}",
        "",
        f"- **Requisito:** al menos {es_num(rfq.required_power_value)} {rfq.required_power_unit} {rfq.required_power_regime}",
        f"- **Tipo de cambio:** {rfq.exchange_rate_note or 'declarado en la RFQ'}",
        f"- **Cotizaciones recibidas / únicas:** {result.total_quotes_received} / {result.unique_quotes_evaluated}",
        f"- **Motor de reglas:** `v{result.rules_version}` · **Extracción:** `{result.extractor_mode}` "
        f"(llamadas LLM: {result.llm_calls_made}, caché: {result.llm_cache_hits}, costo: USD {result.estimated_total_llm_cost_usd})",
        f"- **Generado (UTC):** {result.generated_at_utc}",
        "",
        "## 1. Cuadro comparativo",
        "",
        "| Rank | Oferta | Estado | Potencia reportada | Comparable | Precio (USD) | USD/kW COP* | Entrega | Garantía | Observaciones |",
        "|:---:|:---:|:---|:---|:---|---:|---:|---:|:---|:---|",
    ]
    for d in result.decisions:
        out.append(
            f"| {('#' + str(d.rank)) if d.rank else '—'} | **{d.quote_label}** | {_STATUS_INFO[d.status][0]} | "
            f"{d.reported_power_display or '—'} | {_comparable_cell(d)} | {_price_cell(d)} | "
            f"{usd(d.usd_per_kw_cop) if d.usd_per_kw_cop else '—'} | "
            f"{(str(d.delivery_days) + ' días') if d.delivery_days is not None else '—'} | {_warranty_cell(d)} | {_notes_cell(d)} |"
        )
    out += [
        "",
        "\\* USD/kW COP es informativo (solo ofertas comparables); el ranking prioriza ofertas completas, luego menor precio total y menor plazo.",
        "",
        "## 2. Registro de decisiones y trazabilidad",
        "",
    ]
    for d in result.decisions:
        out.append(f"### Oferta {d.quote_label} — {_STATUS_INFO[d.status][0]}" + (f" (rank #{d.rank})" if d.rank else ""))
        out.append(f"- **Decisión:** {d.rationale}")
        out.append(f"- **Archivo:** `{d.source_file}` · sha256 `{d.document_sha256[:16]}…`")
        out.append("- **Reglas evaluadas:**")
        out += [f"  - `{c.rule_id}` **[{c.outcome.value}]** — {c.detail}" for c in d.rule_checks]
        out.append("- **Fuente de cada dato:**")
        for name, ref in d.source_citations.items():
            out.append(f"  - `{name}` ← `{ref.file_name}:L{ref.line_number}` «{ref.raw_excerpt}»")
        out.append("")

    out += ["## 3. Cola de gobernanza (acciones en estado `PENDING_HUMAN_APPROVAL`)", ""]
    if not result.pending_approvals:
        out.append("Sin acciones pendientes.")
    for act in result.pending_approvals:
        out.append(f"- **`{act.action_id}`** ({act.owner_role} · `{act.status}`): {act.summary}")

    out += ["", "## 4. Borradores de consulta (NO enviados — requieren aprobación humana)", ""]
    if not result.drafts:
        out.append("No se requieren consultas.")
    for dr in result.drafts:
        out.append(f"- **{dr.supplier_name}** (oferta {dr.quote_label}): `borradores_proveedores/consulta_proveedor_{dr.quote_label}.eml`")
        out += [f"  - {c}" for c in dr.requested_clarifications]

    if result.warnings:
        out += ["", "## 5. Advertencias de ejecución", ""]
        out += [f"- {w}" for w in result.warnings]
    return "\n".join(out) + "\n"


def render_html_report(result: EvaluationResult) -> str:
    rfq = result.rfq
    e = html.escape
    rows = []
    for d in result.decisions:
        label, fg, bg = _STATUS_INFO[d.status]
        if d.original_price_display and not d.original_price_display.startswith("USD"):
            if d.exchange_rate_applied is not None:
                sub_price = f"<br><small class='muted'>{e(d.original_price_display)} × {e(es_num(d.exchange_rate_applied, 2))}</small>"
            elif d.status != QuoteStatus.DUPLICATE:
                sub_price = f"<br><small class='muted'>{e(d.original_price_display)} (sin tasa)</small>"
            else:
                sub_price = ""
        else:
            sub_price = ""
        rows.append(
            f"<tr data-status='{e(d.status.value)}'>"
            f"<td class='c'><b>{('#' + str(d.rank)) if d.rank else '—'}</b></td>"
            f"<td class='c'><b>{e(d.quote_label)}</b></td>"
            f"<td><span class='badge' style='color:{fg};background:{bg}'>{e(label)}</span></td>"
            f"<td>{e(d.reported_power_display or '—')}</td>"
            f"<td>{e(_comparable_cell(d))}</td>"
            f"<td class='r'><b>{e(usd(d.normalized_price_usd))}</b>{sub_price}</td>"
            f"<td class='r'>{e(usd(d.usd_per_kw_cop) if d.usd_per_kw_cop else '—')}</td>"
            f"<td class='r'>{e((str(d.delivery_days) + ' días') if d.delivery_days is not None else '—')}</td>"
            f"<td>{e(_warranty_cell(d))}</td>"
            f"<td>{e(_notes_cell(d))}</td>"
            "</tr>"
        )

    cards = []
    for d in result.decisions:
        label, fg, bg = _STATUS_INFO[d.status]
        checks = "".join(
            f"<li><code>{e(c.rule_id)}</code> "
            f"<span class='tag' style='color:{_OUTCOME_COLOR[c.outcome][0]};background:{_OUTCOME_COLOR[c.outcome][1]}'>{e(c.outcome.value)}</span> "
            f"{e(c.detail)}</li>"
            for c in d.rule_checks
        )
        cites = "".join(
            f"<li><code>{e(k)}</code> ← <code>{e(v.file_name)}:L{v.line_number}</code> «{e(v.raw_excerpt)}»</li>"
            for k, v in d.source_citations.items()
        )
        cards.append(
            f"<details class='card' open><summary><b>Oferta {e(d.quote_label)}</b> "
            f"<span class='badge' style='color:{fg};background:{bg}'>{e(label)}</span> — {e(d.rationale)}</summary>"
            f"<p class='muted'>Archivo <code>{e(d.source_file)}</code> · sha256 <code>{e(d.document_sha256[:16])}…</code></p>"
            f"<b>Reglas evaluadas</b><ul>{checks}</ul><b>Fuente de cada dato</b><ul>{cites}</ul></details>"
        )

    gov_items = "".join(
        f"<li><code>{e(a.action_id)}</code> <span class='tag' style='color:#1d4ed8;background:#dbeafe'>{e(a.owner_role)}</span> "
        f"<span class='tag' style='color:#92400e;background:#fef3c7'>{e(a.status)}</span> {e(a.summary)}</li>"
        for a in result.pending_approvals
    ) or "<li>Sin acciones pendientes.</li>"

    drafts_parts = []
    for idx, dr in enumerate(result.drafts):
        drafts_parts.append(
            f"<div class='card'>"
            f"<div class='draft-head'><div><h3>{e(dr.subject)}</h3>"
            f"<p class='muted'>Para: <b>{e(dr.supplier_name)}</b> · Estado: <b>{e(dr.status)}</b> · envío automático: <b>deshabilitado</b></p></div>"
            f"<div class='btn-row'>"
            f"<button class='btn' type='button' onclick='copyDraft({idx}, this)'>Copiar texto</button>"
            f"<button class='btn primary' type='button' onclick='downloadEml({idx})'>Descargar .eml</button>"
            f"</div></div>"
            f"<pre id='draft-body-{idx}'>{e(dr.body)}</pre>"
            f"</div>"
        )
    drafts_html = "".join(drafts_parts) or "<p>No se requieren consultas.</p>"

    warnings_html = ""
    if result.warnings:
        warnings_html = "<div class='card'><h3>Advertencias de ejecución</h3><ul>" + "".join(f"<li>{e(w)}</li>" for w in result.warnings) + "</ul></div>"

    fx_parts = [
        f"1 {curr} = {es_num(rate, 2)} {rfq.target_currency}"
        for curr, rate in rfq.exchange_rates_to_usd.items()
        if curr != rfq.target_currency
    ]
    fx_label = ", ".join(fx_parts) if fx_parts else f"Solo {rfq.target_currency}"

    audit_json_raw = result.model_dump_json(indent=2)
    audit_json_safe = audit_json_raw.replace("</", "<\\/")

    return f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Quote Evaluator — {e(rfq.rfq_id)}</title>
<style>
 :root{{--bg:#f8fafc;--card:#ffffff;--border:#e2e8f0;--ink:#0f172a;--muted:#64748b;--accent:#1d4ed8;--accent-bg:#eff6ff}}
 *{{box-sizing:border-box}}
 body{{font-family:system-ui,-apple-system,Segoe UI,sans-serif;margin:0;background:var(--bg);color:var(--ink)}}
 main{{max-width:1220px;margin:0 auto;padding:28px 20px 56px}}
 .topbar{{display:flex;justify-content:space-between;align-items:flex-start;gap:16px;flex-wrap:wrap;margin-bottom:14px}}
 h1{{margin:0 0 4px;font-size:24px;letter-spacing:-0.01em}} h2{{margin:22px 0 12px;font-size:17px}} h3{{margin:0 0 4px;font-size:15.5px}}
 .pill{{display:inline-flex;align-items:center;gap:6px;padding:4px 10px;border-radius:999px;font-size:12px;font-weight:600;background:#e0f2fe;color:#0369a1;border:1px solid #bae6fd}}
 .muted{{color:var(--muted);font-size:12.5px}}
 .summary{{background:var(--accent-bg);border:1px solid #bfdbfe;border-radius:12px;padding:14px 18px;margin:14px 0 18px;line-height:1.55;font-size:14px}}
 .meta{{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:10px;margin-bottom:20px}}
 .meta div{{background:var(--card);border:1px solid var(--border);border-radius:10px;padding:11px 14px;font-size:13.5px}}
 .tabs{{display:flex;gap:6px;border-bottom:1px solid var(--border);margin-bottom:18px;flex-wrap:wrap}}
 .tab{{appearance:none;background:none;border:none;border-bottom:2px solid transparent;padding:9px 14px;font-size:13.5px;font-weight:600;color:var(--muted);cursor:pointer;border-radius:6px 6px 0 0}}
 .tab:hover{{color:var(--ink);background:#f1f5f9}}
 .tab.active{{color:var(--accent);border-bottom-color:var(--accent);background:#fff}}
 .panel{{display:none}} .panel.active{{display:block}}
 .filters{{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:10px}}
 .chip{{appearance:none;border:1px solid var(--border);background:#fff;color:var(--ink);padding:4px 11px;border-radius:999px;font-size:12px;font-weight:600;cursor:pointer}}
 .chip.active{{background:var(--ink);color:#fff;border-color:var(--ink)}}
 .table-wrap{{overflow-x:auto;border:1px solid var(--border);border-radius:10px;background:var(--card)}}
 table{{width:100%;border-collapse:collapse;font-size:12.75px}}
 th,td{{padding:9px 8px;border-bottom:1px solid var(--border);text-align:left;vertical-align:top}}
 th{{background:#f1f5f9;font-weight:600}} .c{{text-align:center}} .r{{text-align:right;white-space:nowrap}}
 .badge{{display:inline-block;padding:2px 9px;border-radius:999px;font-size:12px;font-weight:600;white-space:nowrap}}
 .tag{{display:inline-block;padding:1px 6px;border-radius:4px;font-size:11.5px;font-weight:600}}
 .card{{background:var(--card);border:1px solid var(--border);border-radius:10px;padding:14px 16px;margin-bottom:12px}}
 .draft-head{{display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap;margin-bottom:8px}}
 .btn-row{{display:flex;gap:8px;flex-wrap:wrap}}
 .btn{{appearance:none;border:1px solid var(--border);background:#fff;color:var(--ink);padding:6px 11px;border-radius:7px;font-size:12.5px;font-weight:600;cursor:pointer}}
 .btn:hover{{background:#f1f5f9}} .btn.primary{{background:var(--accent);color:#fff;border-color:var(--accent)}} .btn.primary:hover{{background:#1e40af}}
 .hitl-banner{{background:#fefce8;border:1px solid #fde047;color:#854d0e;border-radius:10px;padding:10px 14px;font-size:13px;margin-bottom:14px}}
 summary{{cursor:pointer;line-height:1.6}} ul{{margin:6px 0 10px;padding-left:20px}} li{{margin-bottom:5px;line-height:1.45}}
 pre{{white-space:pre-wrap;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12.5px;background:#f8fafc;border:1px solid var(--border);border-radius:8px;padding:12px;margin:8px 0 0;overflow-x:auto}}
 .card pre{{font-family:inherit;font-size:13.5px}}
 #panel-json pre{{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12px;max-height:580px;overflow:auto}}
 code{{background:#f1f5f9;padding:1px 5px;border-radius:4px;font-size:12px}}
</style></head>
<body><main>
<div class="topbar">
 <div>
  <h1>Evaluación de cotizaciones — {e(rfq.rfq_id)}</h1>
  <div class="muted">{e(rfq.title)} · reglas v{e(result.rules_version)} · generado {e(result.generated_at_utc)} (UTC)</div>
 </div>
 <span class="pill">Caso ficticio · Sin envío automático (HITL)</span>
</div>

<div class="summary"><b>Resumen ejecutivo:</b> {e(result.recommendation)}</div>

<div class="meta">
 <div><b>Requisito técnico</b><br>≥ {e(es_num(rfq.required_power_value))} {e(rfq.required_power_unit)} {e(rfq.required_power_regime)}</div>
 <div><b>Tipo de cambio</b><br>{e(fx_label)} (ficticio)</div>
 <div><b>Cotizaciones recibidas / únicas</b><br>{result.total_quotes_received} / {result.unique_quotes_evaluated}</div>
 <div><b>Extracción y costo</b><br>{e(result.extractor_mode)} · LLM: {result.llm_calls_made} (caché {result.llm_cache_hits}) · USD {e(str(result.estimated_total_llm_cost_usd))}</div>
</div>

<nav class="tabs" role="tablist">
 <button class="tab active" type="button" data-tab="comparativo">1. Cuadro comparativo y gobernanza</button>
 <button class="tab" type="button" data-tab="auditoria">2. Auditoría y citas a fuente ({len(result.decisions)})</button>
 <button class="tab" type="button" data-tab="borradores">3. Borradores HITL sin enviar ({len(result.drafts)})</button>
 <button class="tab" type="button" data-tab="json">4. Audit Log JSON</button>
</nav>

<section id="panel-comparativo" class="panel active">
 <div class="filters">
  <button class="chip active" type="button" data-filter="ALL">Todas ({len(result.decisions)})</button>
  <button class="chip" type="button" data-filter="ELIGIBLE">Elegibles</button>
  <button class="chip" type="button" data-filter="OBSERVED_MISSING_DATA">Observadas</button>
  <button class="chip" type="button" data-filter="HOLD_TECHNICAL_AMBIGUITY">Retenidas (técnica)</button>
  <button class="chip" type="button" data-filter="DUPLICATE">Duplicados</button>
 </div>
 <div class="table-wrap"><table><thead><tr><th>Rank</th><th>Oferta</th><th>Estado</th><th>Potencia reportada</th><th>Comparable</th><th class="r">Precio (USD)</th><th class="r">USD/kW COP*</th><th class="r">Entrega</th><th>Garantía</th><th>Observaciones</th></tr></thead>
 <tbody id="compare-tbody">{''.join(rows)}</tbody></table></div>
 <p class="muted">* Informativo, solo para ofertas comparables. El ranking prioriza ofertas completas, luego menor precio total y menor plazo.</p>
 <h2>Cola de gobernanza (estado <code>PENDING_HUMAN_APPROVAL</code>)</h2>
 <div class="card"><ul>{gov_items}</ul></div>
 {warnings_html}
</section>

<section id="panel-auditoria" class="panel">
 <h2>Registro de decisiones, reglas versionadas y trazabilidad línea a línea</h2>
 {''.join(cards)}
</section>

<section id="panel-borradores" class="panel">
 <div class="hitl-banner"><b>Control Human-in-the-Loop activo:</b> ningún correo fue enviado ni existe cliente SMTP. Cada proveedor recibe un borrador aislado sin precios ni nombres de competidores.</div>
 {drafts_html}
</section>

<section id="panel-json" class="panel">
 <div class="card">
  <div class="draft-head">
   <div><h3>audit_log.json</h3><p class="muted">Salida estructurada y auditable generada por el motor Python.</p></div>
   <div class="btn-row">
    <button class="btn" type="button" onclick="copyJson(this)">Copiar JSON</button>
    <button class="btn primary" type="button" onclick="downloadJson()">Descargar JSON</button>
   </div>
  </div>
  <pre id="audit-json-view">{e(audit_json_raw)}</pre>
 </div>
</section>

<script id="audit-data" type="application/json">{audit_json_safe}</script>
<script>
const AUDIT = JSON.parse(document.getElementById('audit-data').textContent);
document.querySelectorAll('.tab').forEach(btn => {{
  btn.addEventListener('click', () => {{
    document.querySelectorAll('.tab').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById('panel-' + btn.dataset.tab).classList.add('active');
  }});
}});
document.querySelectorAll('.chip').forEach(chip => {{
  chip.addEventListener('click', () => {{
    document.querySelectorAll('.chip').forEach(c => c.classList.remove('active'));
    chip.classList.add('active');
    const f = chip.dataset.filter;
    document.querySelectorAll('#compare-tbody tr').forEach(tr => {{
      tr.style.display = (f === 'ALL' || tr.dataset.status === f) ? '' : 'none';
    }});
  }});
}});
function copyDraft(idx, btn) {{
  const text = document.getElementById('draft-body-' + idx).textContent;
  navigator.clipboard.writeText(text).then(() => {{ const old = btn.textContent; btn.textContent = 'Copiado'; setTimeout(() => btn.textContent = old, 1400); }});
}}
function downloadEml(idx) {{
  const dr = AUDIT.drafts[idx];
  const eml = [
    'Subject: ' + dr.subject,
    'To: [completar destinatario del proveedor]',
    'X-Unsent: 1',
    'X-Draft-Status: DRAFT_NOT_SENT - requiere aprobacion humana',
    'Content-Type: text/plain; charset="utf-8"',
    'MIME-Version: 1.0',
    '',
    dr.body
  ].join('\\r\\n');
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([eml], {{type: 'message/rfc822'}}));
  a.download = 'consulta_proveedor_' + dr.quote_label + '.eml';
  a.click();
}}
function copyJson(btn) {{
  navigator.clipboard.writeText(JSON.stringify(AUDIT, null, 2)).then(() => {{ const old = btn.textContent; btn.textContent = 'Copiado'; setTimeout(() => btn.textContent = old, 1400); }});
}}
function downloadJson() {{
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([JSON.stringify(AUDIT, null, 2)], {{type: 'application/json'}}));
  a.download = 'audit_log.json';
  a.click();
}}
</script>
</main></body></html>
"""


def _safe_csv_cell(value: object) -> object:
    """Previene inyección de fórmulas en Excel/Sheets si una celda externa inicia con =, +, - o @."""
    if isinstance(value, str) and value and value[0] in ("=", "+", "-", "@"):
        return "'" + value
    return value


def _write_csv(result: EvaluationResult, path: Path) -> None:
    """Exporta en UTF-8 con BOM para que Excel abra acentos en español sin errores de codificación."""
    with path.open("w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.writer(fh)
        writer.writerow([
            "rank", "oferta", "proveedor", "estado", "potencia_reportada", "potencia_comparable_kw_cop",
            "precio_original", "tasa_aplicada", "precio_usd", "usd_por_kw_cop", "entrega_dias",
            "garantia_meses", "faltantes", "duplicado_de", "archivo", "sha256",
        ])
        for d in result.decisions:
            writer.writerow([
                _safe_csv_cell(v) for v in (
                    d.rank or "", d.quote_label, d.supplier_name, d.status.value, d.reported_power_display or "",
                    d.comparable_power_kw_cop or "", d.original_price_display or "", d.exchange_rate_applied or "",
                    d.normalized_price_usd or "", d.usd_per_kw_cop or "", d.delivery_days if d.delivery_days is not None else "",
                    d.warranty_months if d.warranty_months is not None else "",
                    ";".join(f"{m.field}:{m.kind.value}" for m in d.missing),
                    d.duplicate_of or "", d.source_file, d.document_sha256,
                )
            ])


def _write_eml(subject: str, body: str, path: Path) -> None:
    """Borrador .eml abrible en clientes de correo; sin destinatario y marcado como no enviado."""
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["To"] = "[completar destinatario del proveedor]"
    msg["X-Unsent"] = "1"
    msg["X-Draft-Status"] = "DRAFT_NOT_SENT - requiere aprobacion humana"
    msg.set_content(body, cte="8bit")
    path.write_bytes(bytes(msg))


def write_outputs(result: EvaluationResult, output_dir: Path) -> dict[str, Path]:
    """Escribe auditoría JSON, reportes MD/HTML/CSV y un borrador por proveedor."""
    output_dir.mkdir(parents=True, exist_ok=True)
    drafts_dir = output_dir / "borradores_proveedores"
    drafts_dir.mkdir(parents=True, exist_ok=True)
    for stale in drafts_dir.glob("consulta_proveedor_*"):
        stale.unlink()

    written: dict[str, Path] = {
        "audit_log": output_dir / "audit_log.json",
        "report_md": output_dir / "reporte_comparativo.md",
        "report_html": output_dir / "reporte_comparativo.html",
        "report_csv": output_dir / "comparativo.csv",
    }
    written["audit_log"].write_text(result.model_dump_json(indent=2), encoding="utf-8")
    written["report_md"].write_text(render_markdown_report(result), encoding="utf-8")
    written["report_html"].write_text(render_html_report(result), encoding="utf-8")
    _write_csv(result, written["report_csv"])

    for dr in result.drafts:
        stem = drafts_dir / f"consulta_proveedor_{dr.quote_label}"
        md = stem.with_suffix(".md")
        md.write_text(
            f"> **BORRADOR NO ENVIADO** — requiere revisión y aprobación humana antes de enviarse.\n\n"
            f"**Asunto:** {dr.subject}\n\n**Para:** {dr.supplier_name} — [completar destinatario]\n\n---\n\n{dr.body}\n",
            encoding="utf-8",
        )
        eml = stem.with_suffix(".eml")
        _write_eml(dr.subject, dr.body, eml)
        written[f"draft_{dr.quote_label}_md"] = md
        written[f"draft_{dr.quote_label}_eml"] = eml
    return written
