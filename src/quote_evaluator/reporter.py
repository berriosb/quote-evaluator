from __future__ import annotations

import csv
import html
from email.message import EmailMessage
from pathlib import Path

from quote_evaluator.fmt import FIELD_LABELS_ES, es_num, usd
from quote_evaluator.models import DecisionRecord, EvaluationResult, QuoteStatus, RuleOutcome

_STATUS_INFO = {
    QuoteStatus.ELIGIBLE: ("Elegible", "#0E6B5E", "#E6F4F1", "#B5DFD7"),
    QuoteStatus.OBSERVED_MISSING_DATA: ("Observada · faltan datos", "#9A4D08", "#FEF5E7", "#F6D7A7"),
    QuoteStatus.HOLD_TECHNICAL_AMBIGUITY: ("Retenida · no comparable", "#A61D24", "#FDF0F0", "#F3C2C4"),
    QuoteStatus.REJECTED_UNDER_SPEC: ("Rechazada · bajo requisito", "#8C1A20", "#FDF0F0", "#F3C2C4"),
    QuoteStatus.DUPLICATE: ("Duplicado", "#475467", "#F2F4F7", "#D8DEE6"),
    QuoteStatus.BLOCKED_ERROR: ("Bloqueada · error de datos", "#7A151B", "#FCE8E8", "#EAB5B8"),
}

_OUTCOME_COLOR = {
    RuleOutcome.PASS: ("#0E6B5E", "#E6F4F1"),
    RuleOutcome.WARN: ("#9A4D08", "#FEF5E7"),
    RuleOutcome.HOLD: ("#A61D24", "#FDF0F0"),
    RuleOutcome.FAIL: ("#8C1A20", "#FCE8E8"),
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


def _build_source_docs_html(result: EvaluationResult, source_texts: dict[str, str] | None) -> str:
    e = html.escape
    if not source_texts:
        return "<div class='card'><p class='muted'>Ejecuta el pipeline con archivos fuente locales para previsualizar los documentos completos aquí.</p></div>"

    decision_by_file = {d.source_file: d for d in result.decisions}
    cited_lines_by_file: dict[str, set[int]] = {}
    for d in result.decisions:
        s = cited_lines_by_file.setdefault(d.source_file, set())
        for ref in d.source_citations.values():
            if ref.line_number is not None:
                s.add(ref.line_number)

    cards: list[str] = []
    for fname, raw_text in sorted(source_texts.items()):
        dec = decision_by_file.get(fname)
        sha_short = dec.document_sha256[:16] if dec else "—"
        dup_pill = ""
        if dec and dec.duplicate_of:
            dup_pill = f"<span class='tag' style='color:#475467;background:#F2F4F7'>SHA-256 idéntico a {e(dec.duplicate_of)}</span>"
        elif dec:
            label, fg, bg, _ = _STATUS_INFO[dec.status]
            dup_pill = f"<span class='tag' style='color:{fg};background:{bg}'>{e(label)}</span>"

        cited = cited_lines_by_file.get(fname, set())
        line_rows: list[str] = []
        for idx, line in enumerate(raw_text.splitlines(), start=1):
            cls = "src-line cited" if idx in cited else "src-line"
            line_rows.append(
                f"<div class='{cls}' id='src-{e(fname)}-L{idx}' data-file='{e(fname)}' data-line='{idx}'>"
                f"<span class='ln'>{idx}</span><span class='lc'>{e(line) if line else ' '}</span></div>"
            )
        cards.append(
            f"<article class='card src-card' id='doc-{e(fname)}'>"
            f"<div class='src-head'>"
            f"<div><code class='file-title'>{e(fname)}</code> {dup_pill}</div>"
            f"<span class='mono muted'>sha256: {e(sha_short)}…</span>"
            f"</div>"
            f"<div class='src-body'>{''.join(line_rows)}</div>"
            f"</article>"
        )
    return f"<div class='src-grid'>{''.join(cards)}</div>"


def render_html_report(
    result: EvaluationResult,
    source_texts: dict[str, str] | None = None,
) -> str:
    rfq = result.rfq
    e = html.escape
    has_sources = bool(source_texts)

    rows = []
    for d in result.decisions:
        label, fg, bg, bd = _STATUS_INFO[d.status]
        if d.original_price_display and not d.original_price_display.startswith("USD"):
            if d.exchange_rate_applied is not None:
                sub_price = f"<br><small class='muted mono'>{e(d.original_price_display)} × {e(es_num(d.exchange_rate_applied, 2))}</small>"
            elif d.status != QuoteStatus.DUPLICATE:
                sub_price = f"<br><small class='muted mono'>{e(d.original_price_display)} (sin tasa)</small>"
            else:
                sub_price = ""
        else:
            sub_price = ""

        rank_html = (
            f"<span class='rank-badge rank-{d.rank}'>#{d.rank}</span>"
            if d.rank is not None
            else "<span class='muted'>—</span>"
        )
        rows.append(
            f"<tr class='row-click' data-status='{e(d.status.value)}' data-audit-label='{e(d.quote_label)}' title='Clic para inspeccionar auditoría y citas de Oferta {e(d.quote_label)}'>"
            f"<td class='c'>{rank_html}</td>"
            f"<td class='c'><span class='offer-code'>{e(d.quote_label)}</span></td>"
            f"<td><span class='badge' style='color:{fg};background:{bg};border-color:{bd}'>{e(label)}</span></td>"
            f"<td class='mono nowrap'>{e(d.reported_power_display or '—')}</td>"
            f"<td class='mono nowrap'>{e(_comparable_cell(d))}</td>"
            f"<td class='r mono'><b>{e(usd(d.normalized_price_usd))}</b>{sub_price}</td>"
            f"<td class='r mono'>{e(usd(d.usd_per_kw_cop) if d.usd_per_kw_cop else '—')}</td>"
            f"<td class='r mono'>{e((str(d.delivery_days) + ' d') if d.delivery_days is not None else '—')}</td>"
            f"<td>{e(_warranty_cell(d))}</td>"
            f"<td class='obs-col'>{e(_notes_cell(d))}</td>"
            "</tr>"
        )

    cards = []
    for d in result.decisions:
        label, fg, bg, bd = _STATUS_INFO[d.status]
        checks = "".join(
            f"<li><code class='rule-id'>{e(c.rule_id)}</code> "
            f"<span class='tag' style='color:{_OUTCOME_COLOR[c.outcome][0]};background:{_OUTCOME_COLOR[c.outcome][1]}'>{e(c.outcome.value)}</span> "
            f"<span>{e(c.detail)}</span></li>"
            for c in d.rule_checks
        )
        cites_items = []
        for k, v in d.source_citations.items():
            loc = f"{v.file_name}:L{v.line_number}"
            if has_sources and v.line_number is not None:
                loc_html = f"<button type='button' class='cite-btn' data-src-file='{e(v.file_name)}' data-src-line='{v.line_number}'>{e(loc)} ↗</button>"
            else:
                loc_html = f"<code>{e(loc)}</code>"
            cites_items.append(
                f"<li><code class='field-key'>{e(k)}</code> {loc_html} <span class='excerpt'>«{e(v.raw_excerpt)}»</span></li>"
            )
        cards.append(
            f"<details class='card audit-card' id='audit-{e(d.quote_label)}' open>"
            f"<summary><div class='audit-sum-left'>"
            f"<span class='offer-code'>{e(d.quote_label)}</span>"
            f"<span class='badge' style='color:{fg};background:{bg};border-color:{bd}'>{e(label)}</span>"
            f"<span class='rationale-line'>{e(d.rationale)}</span>"
            f"</div></summary>"
            f"<div class='audit-body'>"
            f"<div class='audit-meta'>Archivo <code>{e(d.source_file)}</code> · SHA-256 <code class='mono'>{e(d.document_sha256[:16])}…</code> · Fingerprint <code class='mono'>{e(d.content_fingerprint[:12])}…</code></div>"
            f"<div class='audit-cols'>"
            f"<div><h4>Reglas evaluadas</h4><ul class='audit-list'>{checks}</ul></div>"
            f"<div><h4>Trazabilidad a fuente</h4><ul class='audit-list'>{''.join(cites_items)}</ul></div>"
            f"</div></div></details>"
        )

    gov_rows = "".join(
        "<tr>"
        f"<td class='mono nowrap'><code>{e(a.action_id)}</code></td>"
        f"<td class='nowrap'><span class='tag role-tag'>{e(a.owner_role)}</span></td>"
        f"<td class='nowrap'><span class='tag pending-tag'>{e(a.status)}</span></td>"
        f"<td>{e(a.summary)}</td>"
        "</tr>"
        for a in result.pending_approvals
    ) or "<tr><td colspan='4' class='muted'>Sin acciones pendientes.</td></tr>"

    drafts_parts = []
    for idx, dr in enumerate(result.drafts):
        drafts_parts.append(
            f"<article class='card draft-card'>"
            f"<div class='draft-head'>"
            f"<div><div class='draft-kicker'><span class='tag pending-tag'>{e(dr.status)}</span> <span class='mono muted'>{e(dr.draft_id)} · envío automático: deshabilitado</span></div>"
            f"<h3>{e(dr.subject)}</h3></div>"
            f"<div class='btn-row'>"
            f"<button class='btn' type='button' onclick='copyDraft({idx}, this)'>Copiar cuerpo</button>"
            f"<button class='btn primary' type='button' onclick='downloadEml({idx})'>Descargar .eml</button>"
            f"</div></div>"
            f"<div class='mail-headers'>"
            f"<div><span>Para:</span> <b>{e(dr.supplier_name)}</b> <span class='muted'>[completar destinatario]</span></div>"
            f"<div><span>Cabeceras:</span> <code>X-Unsent: 1</code> · <code>X-Draft-Status: DRAFT_NOT_SENT</code></div>"
            f"</div>"
            f"<pre class='mail-body' id='draft-body-{idx}'>{e(dr.body)}</pre>"
            f"</article>"
        )
    drafts_html = "".join(drafts_parts) or "<div class='card'><p class='muted'>No se requieren consultas adicionales.</p></div>"

    warnings_html = ""
    if result.warnings:
        warnings_html = "<div class='card warn-card'><h3>Advertencias de ejecución</h3><ul>" + "".join(f"<li>{e(w)}</li>" for w in result.warnings) + "</ul></div>"

    fx_parts = [
        f"1 {curr} = {es_num(rate, 2)} {rfq.target_currency}"
        for curr, rate in rfq.exchange_rates_to_usd.items()
        if curr != rfq.target_currency
    ]
    fx_label = ", ".join(fx_parts) if fx_parts else f"Solo {rfq.target_currency}"

    source_docs_html = _build_source_docs_html(result, source_texts)
    audit_json_raw = result.model_dump_json(indent=2)
    audit_json_safe = audit_json_raw.replace("</", "<\\/")
    sources_tab_btn = (
        f"<button class='tab' type='button' data-tab='fuentes'>4. Documentos fuente ({len(source_texts or {})})</button>"
        if has_sources
        else ""
    )
    json_tab_num = "5" if has_sources else "4"

    # Contadores para filtros
    status_counts: dict[str, int] = {}
    for d in result.decisions:
        status_counts[d.status.value] = status_counts.get(d.status.value, 0) + 1

    return f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Quote Evaluator — {e(rfq.rfq_id)}</title>
<meta name="description" content="Evaluación auditable de cotizaciones de generadores industriales con trazabilidad a fuente, reglas ISO 8528-1 sin alucinaciones y borradores HITL.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
 :root{{
  --canvas:#F5F4F0; --surface:#FFFFFF; --surface-sub:#FAFAF8; --surface-head:#F1EFEA;
  --border:#E4E1D9; --border-strong:#D0CCC1;
  --ink:#14171A; --ink-sec:#3C424B; --muted:#666D77;
  --teal:#0E6B5E; --teal-bg:#E6F4F1; --teal-bd:#B5DFD7;
  --amber:#9A4D08; --amber-bg:#FEF5E7; --amber-bd:#F6D7A7;
  --red:#A61D24; --red-bg:#FDF0F0;
  --mono:'IBM Plex Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
  --sans:'IBM Plex Sans', system-ui, -apple-system, Segoe UI, sans-serif;
  --shadow:0 1px 2px rgba(20,23,26,.04), 0 4px 12px rgba(20,23,26,.03);
 }}
 *{{box-sizing:border-box}}
 body{{font-family:var(--sans);margin:0;background:var(--canvas);color:var(--ink);-webkit-font-smoothing:antialiased;line-height:1.5}}
 .site-header{{background:var(--surface);border-bottom:1px solid var(--border)}}
 .header-inner{{max-width:1240px;margin:0 auto;padding:22px 24px;display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap}}
 .eyebrow{{font-family:var(--mono);font-size:11.5px;letter-spacing:.06em;text-transform:uppercase;color:var(--teal);font-weight:600;margin-bottom:4px}}
 h1{{margin:0;font-size:24px;font-weight:700;letter-spacing:-0.02em;line-height:1.2}}
 .subtitle{{margin-top:4px;color:var(--muted);font-size:13px}}
 .header-actions{{display:flex;align-items:center;gap:10px;flex-wrap:wrap}}
 .status-chip{{font-family:var(--mono);font-size:11.5px;font-weight:500;padding:5px 10px;border-radius:6px;background:var(--surface-sub);border:1px solid var(--border);color:var(--ink-sec)}}
 .repo-link{{font-size:12.5px;font-weight:600;color:var(--ink);text-decoration:none;padding:6px 12px;border-radius:6px;border:1px solid var(--border-strong);background:var(--surface);transition:background .15s,border-color .15s}}
 .repo-link:hover{{background:var(--surface-head);border-color:var(--ink)}}

 main{{max-width:1240px;margin:0 auto;padding:24px 24px 64px}}
 h2{{margin:26px 0 12px;font-size:15.5px;font-weight:700;letter-spacing:-0.01em;color:var(--ink)}}
 h3{{margin:0 0 4px;font-size:15px;font-weight:600}}
 h4{{margin:0 0 8px;font-size:12px;font-family:var(--mono);text-transform:uppercase;letter-spacing:.05em;color:var(--muted)}}
 .muted{{color:var(--muted);font-size:12.5px}}
 .mono{{font-family:var(--mono);font-variant-numeric:tabular-nums}}

 .exec-summary{{background:var(--surface);border:1px solid var(--border);border-left:3.5px solid var(--teal);border-radius:10px;padding:16px 20px;box-shadow:var(--shadow);margin-bottom:16px}}
 .exec-label{{font-family:var(--mono);font-size:11px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:var(--teal);margin-bottom:5px}}
 .exec-summary p{{margin:0;font-size:14px;color:var(--ink);line-height:1.6}}

 .kpi-grid{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin-bottom:22px}}
 .kpi{{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:13px 16px;box-shadow:var(--shadow)}}
 .kpi-label{{font-size:11.5px;font-weight:600;color:var(--muted);text-transform:uppercase;letter-spacing:.04em;margin-bottom:5px}}
 .kpi-val{{font-family:var(--mono);font-size:16px;font-weight:600;color:var(--ink);font-variant-numeric:tabular-nums}}
 .kpi-sub{{font-size:12px;color:var(--muted);margin-top:2px}}

 .tabs{{display:flex;gap:4px;border-bottom:1px solid var(--border-strong);margin-bottom:18px;overflow-x:auto}}
 .tab{{appearance:none;background:none;border:none;border-bottom:2px solid transparent;padding:10px 14px;font-family:var(--sans);font-size:13.5px;font-weight:600;color:var(--muted);cursor:pointer;white-space:nowrap;transition:color .15s,border-color .15s}}
 .tab:hover{{color:var(--ink)}}
 .tab.active{{color:var(--ink);border-bottom-color:var(--teal)}}
 .panel{{display:none;animation:fadeIn .18s ease}} .panel.active{{display:block}}
 @keyframes fadeIn{{from{{opacity:0;transform:translateY(3px)}}to{{opacity:1;transform:none}}}}

 .toolbar{{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:10px}}
 .filters{{display:flex;gap:6px;flex-wrap:wrap}}
 .chip{{appearance:none;border:1px solid var(--border-strong);background:var(--surface);color:var(--ink-sec);padding:5px 11px;border-radius:999px;font-family:var(--sans);font-size:12px;font-weight:600;cursor:pointer;transition:all .15s}}
 .chip:hover{{border-color:var(--ink);color:var(--ink)}}
 .chip.active{{background:var(--ink);color:#fff;border-color:var(--ink)}}

 .table-wrap{{overflow-x:auto;border:1px solid var(--border);border-radius:10px;background:var(--surface);box-shadow:var(--shadow)}}
 table{{width:100%;border-collapse:collapse;font-size:13px}}
 th,td{{padding:10px 10px;border-bottom:1px solid var(--border);text-align:left;vertical-align:top}}
 tbody tr:last-child td{{border-bottom:none}}
 th{{background:var(--surface-head);font-weight:600;font-size:12px;color:var(--ink-sec);white-space:nowrap}}
 .row-click{{cursor:pointer;transition:background .12s}}
 .row-click:hover{{background:#F8F7F4}}
 .c{{text-align:center}} .r{{text-align:right;white-space:nowrap}} .nowrap{{white-space:nowrap}}
 .obs-col{{min-width:190px;font-size:12.5px;color:var(--ink-sec)}}
 .rank-badge{{display:inline-flex;align-items:center;justify-content:center;width:28px;height:24px;border-radius:6px;font-family:var(--mono);font-size:12px;font-weight:600;background:var(--surface-head);color:var(--ink)}}
 .rank-1{{background:var(--teal);color:#fff}}
 .offer-code{{display:inline-flex;align-items:center;justify-content:center;min-width:28px;padding:2px 7px;border-radius:6px;font-family:var(--mono);font-size:12.5px;font-weight:600;background:var(--surface-head);border:1px solid var(--border);color:var(--ink)}}
 .badge{{display:inline-block;padding:2px 9px;border-radius:999px;font-size:11.5px;font-weight:600;white-space:nowrap;border:1px solid transparent}}
 .tag{{display:inline-block;padding:2px 7px;border-radius:5px;font-family:var(--mono);font-size:11px;font-weight:600;white-space:nowrap}}
 .role-tag{{color:#1E3A5F;background:#EAF1F8}}
 .pending-tag{{color:var(--amber);background:var(--amber-bg)}}

 .note-grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin-top:14px}}
 .note-box{{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:13px 16px;font-size:13px;color:var(--ink-sec)}}
 .note-box strong{{color:var(--ink);display:block;margin-bottom:4px;font-size:13px}}

 .card{{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:15px 18px;margin-bottom:12px;box-shadow:var(--shadow)}}
 .audit-card summary{{cursor:pointer;list-style:none}}
 .audit-card summary::-webkit-details-marker{{display:none}}
 .audit-sum-left{{display:flex;align-items:center;gap:10px;flex-wrap:wrap}}
 .rationale-line{{font-size:13.5px;color:var(--ink-sec);flex:1;min-width:240px}}
 .audit-body{{margin-top:12px;padding-top:12px;border-top:1px solid var(--border)}}
 .audit-meta{{font-size:12px;color:var(--muted);margin-bottom:12px}}
 .audit-cols{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}}
 .audit-list{{margin:0;padding-left:0;list-style:none}}
 .audit-list li{{margin-bottom:7px;font-size:13px;color:var(--ink-sec);display:flex;align-items:baseline;gap:7px;flex-wrap:wrap}}
 .rule-id,.field-key{{font-family:var(--mono);font-size:11.5px;background:var(--surface-head);padding:2px 6px;border-radius:4px;color:var(--ink)}}
 .cite-btn{{appearance:none;border:1px solid var(--teal-bd);background:var(--teal-bg);color:var(--teal);font-family:var(--mono);font-size:11.5px;font-weight:600;padding:1px 7px;border-radius:4px;cursor:pointer;transition:background .15s}}
 .cite-btn:hover{{background:#d2ece6}}
 .excerpt{{color:var(--muted);font-size:12.5px}}

 .hitl-banner{{background:var(--amber-bg);border:1px solid var(--amber-bd);color:#783B05;border-radius:10px;padding:12px 16px;font-size:13px;margin-bottom:14px}}
 .draft-head{{display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap;margin-bottom:10px}}
 .draft-kicker{{display:flex;align-items:center;gap:8px;margin-bottom:5px;flex-wrap:wrap}}
 .mail-headers{{background:var(--surface-sub);border:1px solid var(--border);border-radius:8px;padding:9px 12px;font-size:12.5px;margin-bottom:10px;display:grid;gap:4px}}
 .mail-headers span:first-child{{color:var(--muted);font-weight:600;margin-right:4px}}
 .mail-body{{white-space:pre-wrap;font-family:var(--sans);font-size:13.5px;line-height:1.6;background:var(--surface-sub);border:1px solid var(--border);border-radius:8px;padding:14px 16px;margin:0;color:var(--ink)}}
 .btn-row{{display:flex;gap:8px;flex-wrap:wrap}}
 .btn{{appearance:none;border:1px solid var(--border-strong);background:var(--surface);color:var(--ink);padding:6px 12px;border-radius:7px;font-family:var(--sans);font-size:12.5px;font-weight:600;cursor:pointer;transition:all .15s}}
 .btn:hover{{background:var(--surface-head)}}
 .btn.primary{{background:var(--ink);color:#fff;border-color:var(--ink)}}
 .btn.primary:hover{{background:#2A3038}}

 .src-grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}}
 .src-card{{padding:0;overflow:hidden}}
 .src-head{{padding:10px 14px;background:var(--surface-head);border-bottom:1px solid var(--border);display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap}}
 .file-title{{font-family:var(--mono);font-weight:600;font-size:12.5px;background:none;padding:0}}
 .src-body{{padding:8px 0;font-family:var(--mono);font-size:12.5px}}
 .src-line{{display:grid;grid-template-columns:36px 1fr;padding:2px 12px;transition:background .25s}}
 .src-line.cited{{background:#F2FAF8}}
 .src-line.flash{{background:#FDE68A !important}}
 .ln{{color:var(--muted);user-select:none;text-align:right;padding-right:12px}}
 .lc{{white-space:pre-wrap;color:var(--ink)}}

 .json-pre{{background:#16191D;color:#E6E9EE;border-radius:8px;padding:16px;font-family:var(--mono);font-size:12px;line-height:1.55;max-height:600px;overflow:auto;margin:10px 0 0}}
 code{{font-family:var(--mono);background:var(--surface-head);padding:1px 5px;border-radius:4px;font-size:12px}}

 footer{{max-width:1240px;margin:0 auto;padding:18px 24px 36px;border-top:1px solid var(--border);display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;font-size:12.5px;color:var(--muted)}}
 footer a{{color:var(--ink-sec);text-decoration:none;font-weight:500}} footer a:hover{{text-decoration:underline}}

 @media (max-width:960px){{
  .kpi-grid,.audit-cols,.note-grid,.src-grid{{grid-template-columns:1fr}}
  .header-inner,main{{padding-left:16px;padding-right:16px}}
 }}
</style></head>
<body>
<header class="site-header">
 <div class="header-inner">
  <div>
   <div class="eyebrow">Evaluación Auditable de Cotizaciones · Reglas v{e(result.rules_version)}</div>
   <h1>{e(rfq.title)}</h1>
   <div class="subtitle">Solicitud <code class="mono">{e(rfq.rfq_id)}</code> · Generado <span class="mono">{e(result.generated_at_utc)}</span> (UTC)</div>
  </div>
  <div class="header-actions">
   <span class="status-chip">Caso ficticio · HITL sin envío</span>
   <a class="repo-link" href="https://github.com/berriosb/quote-evaluator" target="_blank" rel="noopener">Ver código en GitHub ↗</a>
  </div>
 </div>
</header>

<main>
 <section class="exec-summary" aria-label="Resumen ejecutivo">
  <div class="exec-label">Decisión preliminar</div>
  <p>{e(result.recommendation)}</p>
 </section>

 <section class="kpi-grid" aria-label="Indicadores clave">
  <div class="kpi">
   <div class="kpi-label">Requisito mínimo</div>
   <div class="kpi-val">≥ {e(es_num(rfq.required_power_value))} {e(rfq.required_power_unit)} {e(rfq.required_power_regime)}</div>
   <div class="kpi-sub">Sin equivalencias implícitas (ISO 8528-1)</div>
  </div>
  <div class="kpi">
   <div class="kpi-label">Tipo de cambio</div>
   <div class="kpi-val">{e(fx_label)}</div>
   <div class="kpi-sub">Tasa ficticia exacta con Decimal</div>
  </div>
  <div class="kpi">
   <div class="kpi-label">Cotizaciones evaluadas</div>
   <div class="kpi-val">{result.unique_quotes_evaluated} únicas / {result.total_quotes_received} recibidas</div>
   <div class="kpi-sub">Duplicados filtrados por SHA-256</div>
  </div>
  <div class="kpi">
   <div class="kpi-label">Extracción y costo IA</div>
   <div class="kpi-val">{'USD 0,00' if result.estimated_total_llm_cost_usd == 0 else f'USD {e(str(result.estimated_total_llm_cost_usd))}'}</div>
   <div class="kpi-sub">Modo {e(result.extractor_mode)} · LLM: {result.llm_calls_made} (caché {result.llm_cache_hits})</div>
  </div>
 </section>

 <nav class="tabs" role="tablist">
  <button class="tab active" type="button" data-tab="comparativo">1. Cuadro comparativo y gobernanza</button>
  <button class="tab" type="button" data-tab="auditoria">2. Auditoría y citas ({len(result.decisions)})</button>
  <button class="tab" type="button" data-tab="borradores">3. Borradores HITL sin enviar ({len(result.drafts)})</button>
  {sources_tab_btn}
  <button class="tab" type="button" data-tab="json">{json_tab_num}. Audit Log JSON</button>
 </nav>

 <section id="panel-comparativo" class="panel active">
  <div class="toolbar">
   <div class="filters">
    <button class="chip active" type="button" data-filter="ALL">Todas ({len(result.decisions)})</button>
    <button class="chip" type="button" data-filter="ELIGIBLE">Elegibles ({status_counts.get('ELIGIBLE', 0)})</button>
    <button class="chip" type="button" data-filter="OBSERVED_MISSING_DATA">Observadas ({status_counts.get('OBSERVED_MISSING_DATA', 0)})</button>
    <button class="chip" type="button" data-filter="HOLD_TECHNICAL_AMBIGUITY">Retenidas ({status_counts.get('HOLD_TECHNICAL_AMBIGUITY', 0)})</button>
    <button class="chip" type="button" data-filter="DUPLICATE">Duplicados ({status_counts.get('DUPLICATE', 0)})</button>
   </div>
   <span class="muted">Haz clic en cualquier fila para ver sus reglas y citas a fuente</span>
  </div>

  <div class="table-wrap"><table>
   <thead><tr>
    <th class="c">Rank</th><th class="c">Oferta</th><th>Estado</th><th>Potencia reportada</th><th>Comparable</th>
    <th class="r">Precio (USD)</th><th class="r">USD/kW COP*</th><th class="r">Entrega</th><th>Garantía</th><th>Observaciones</th>
   </tr></thead>
   <tbody id="compare-tbody">{''.join(rows)}</tbody>
  </table></div>
  <p class="muted">* USD/kW COP es informativo (solo ofertas comparables). El ranking prioriza ofertas completas, luego menor precio total y menor plazo.</p>

  <div class="note-grid">
   <div class="note-box">
    <strong>Por qué no se convierte 1.500 kVA PRP a kW COP</strong>
    Bajo ISO 8528-1, <code>PRP</code> (Prime Rated Power) y <code>COP</code> (Continuous Operating Power) son regímenes distintos y <code>kVA → kW</code> depende del factor de potencia del alternador. Aplicar un factor asumido (ej. 0,8) induciría un error de ingeniería; el motor bloquea la comparación y genera consulta técnica.
   </div>
   <div class="note-box">
    <strong>Deduplicación y trazabilidad verificable</strong>
    Cada documento se hashea en SHA-256 antes de comparar: <code>A2</code> coincide byte a byte con <code>A</code> y se excluye del ranking sin perder rastro en auditoría. Cada campo extraído apunta al archivo y línea exacta de origen.
   </div>
  </div>

  <h2>Cola de gobernanza — acciones en estado <code>PENDING_HUMAN_APPROVAL</code></h2>
  <div class="table-wrap"><table>
   <thead><tr><th>ID</th><th>Responsable</th><th>Estado</th><th>Acción requerida antes de continuar</th></tr></thead>
   <tbody>{gov_rows}</tbody>
  </table></div>
  {warnings_html}
 </section>

 <section id="panel-auditoria" class="panel">
  <h2>Registro de decisiones, reglas versionadas y trazabilidad a fuente</h2>
  {''.join(cards)}
 </section>

 <section id="panel-borradores" class="panel">
  <div class="hitl-banner"><b>Control Human-in-the-Loop (HITL) obligatorio:</b> este sistema no incluye cliente SMTP ni realiza envíos automáticos. Cada proveedor recibe un borrador aislado sin exponer precios, nombres ni condiciones de otros ofertantes.</div>
  {drafts_html}
 </section>

 {f'<section id="panel-fuentes" class="panel"><h2>Documentos fuente evaluados (líneas citadas resaltadas)</h2>{source_docs_html}</section>' if has_sources else ''}

 <section id="panel-json" class="panel">
  <div class="card">
   <div class="draft-head">
    <div><h3>audit_log.json</h3><p class="muted">Salida estructurada e inmutable generada por el motor determinístico Python.</p></div>
    <div class="btn-row">
     <button class="btn" type="button" onclick="copyJson(this)">Copiar JSON</button>
     <button class="btn primary" type="button" onclick="downloadJson()">Descargar JSON</button>
    </div>
   </div>
   <pre class="json-pre" id="audit-json-view">{e(audit_json_raw)}</pre>
  </div>
 </section>
</main>

<footer>
 <div>Quote Evaluator · Motor determinístico en Python + Pydantic + Decimal · Sin credenciales ni datos reales</div>
 <div><a href="https://github.com/berriosb/quote-evaluator" target="_blank" rel="noopener">Repositorio GitHub</a> · <a href="https://github.com/berriosb/quote-evaluator/blob/main/docs/DECISIONES.md" target="_blank" rel="noopener">Seguridad, Errores y Costos</a></div>
</footer>

<script id="audit-data" type="application/json">{audit_json_safe}</script>
<script>
const AUDIT = JSON.parse(document.getElementById('audit-data').textContent);

function activateTab(tabName) {{
  document.querySelectorAll('.tab').forEach(b => b.classList.toggle('active', b.dataset.tab === tabName));
  document.querySelectorAll('.panel').forEach(p => p.classList.toggle('active', p.id === 'panel-' + tabName));
}}

document.querySelectorAll('.tab').forEach(btn => {{
  btn.addEventListener('click', () => activateTab(btn.dataset.tab));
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

document.querySelectorAll('.row-click').forEach(tr => {{
  tr.addEventListener('click', () => jumpToAudit(tr.dataset.auditLabel));
}});

document.querySelectorAll('.cite-btn').forEach(btn => {{
  btn.addEventListener('click', () => jumpToSource(btn.dataset.srcFile, btn.dataset.srcLine));
}});

function jumpToAudit(label) {{
  activateTab('auditoria');
  const el = document.getElementById('audit-' + label);
  if (el) {{ el.open = true; el.scrollIntoView({{behavior:'smooth', block:'center'}}); }}
}}

function jumpToSource(file, line) {{
  activateTab('fuentes');
  const el = document.getElementById('src-' + file + '-L' + line);
  if (el) {{
    el.scrollIntoView({{behavior:'smooth', block:'center'}});
    el.classList.add('flash');
    setTimeout(() => el.classList.remove('flash'), 1800);
  }}
}}

function copyDraft(idx, btn) {{
  const text = document.getElementById('draft-body-' + idx).textContent;
  navigator.clipboard.writeText(text).then(() => {{ const old = btn.textContent; btn.textContent = 'Copiado ✓'; setTimeout(() => btn.textContent = old, 1400); }});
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
  navigator.clipboard.writeText(JSON.stringify(AUDIT, null, 2)).then(() => {{ const old = btn.textContent; btn.textContent = 'Copiado ✓'; setTimeout(() => btn.textContent = old, 1400); }});
}}

function downloadJson() {{
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([JSON.stringify(AUDIT, null, 2)], {{type: 'application/json'}}));
  a.download = 'audit_log.json';
  a.click();
}}
</script>
</body></html>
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


def write_outputs(
    result: EvaluationResult,
    output_dir: Path,
    source_texts: dict[str, str] | None = None,
) -> dict[str, Path]:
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
    written["report_html"].write_text(render_html_report(result, source_texts=source_texts), encoding="utf-8")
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
