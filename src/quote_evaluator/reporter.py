from __future__ import annotations

import csv
import html
import json
import shutil
from datetime import datetime
from decimal import Decimal
from email.message import EmailMessage
from pathlib import Path

from quote_evaluator.fmt import FIELD_LABELS_ES, es_num, usd
from quote_evaluator.models import DecisionRecord, EvaluationResult, QuoteStatus, RuleOutcome

_STATUS_INFO = {
    QuoteStatus.ELIGIBLE: ("Elegible", "ok", "benchmark"),
    QuoteStatus.OBSERVED_MISSING_DATA: ("Observada · faltan datos", "warn", "partial"),
    QuoteStatus.HOLD_TECHNICAL_AMBIGUITY: ("En aclaración técnica", "hold", "station"),
    QuoteStatus.REJECTED_UNDER_SPEC: ("Rechazada · bajo requisito", "err", "cross"),
    QuoteStatus.DUPLICATE: ("Duplicado", "dup", "parallel"),
    QuoteStatus.BLOCKED_ERROR: ("Bloqueada · error de datos", "err", "cross"),
}

_STATUS_PRIORITY = {
    QuoteStatus.ELIGIBLE: 0,
    QuoteStatus.OBSERVED_MISSING_DATA: 1,
    QuoteStatus.HOLD_TECHNICAL_AMBIGUITY: 2,
    QuoteStatus.REJECTED_UNDER_SPEC: 3,
    QuoteStatus.BLOCKED_ERROR: 4,
    QuoteStatus.DUPLICATE: 5,
}

_STATUS_BUCKET = {
    QuoteStatus.ELIGIBLE: "ELIGIBLE",
    QuoteStatus.OBSERVED_MISSING_DATA: "ACTION",
    QuoteStatus.HOLD_TECHNICAL_AMBIGUITY: "ACTION",
    QuoteStatus.REJECTED_UNDER_SPEC: "EXCLUDED",
    QuoteStatus.BLOCKED_ERROR: "EXCLUDED",
    QuoteStatus.DUPLICATE: "EXCLUDED",
}

_OUTCOME_META = {
    RuleOutcome.PASS: ("Cumple", "ok", "check"),
    RuleOutcome.WARN: ("Alerta", "warn", "alert"),
    RuleOutcome.HOLD: ("Retenida", "hold", "pause"),
    RuleOutcome.FAIL: ("Falla", "err", "cross"),
}

_RULE_TITLES_ES = {
    "R-DUP-001": ("Control de duplicados", "D"),
    "R-CMP-001": ("Completitud documental", "C"),
    "R-CUR-001": ("Normalización cambiaria", "M"),
    "R-PWR-001": ("Potencia ISO 8528-1", "P"),
    "R-EXT-001": ("Integridad de extracción", "E"),
}

_MISSING_LABEL = {
    "ABSENT": "no informada",
    "DECLARED_NOT_INDICATED": 'declarada "no indicada"',
    "UNPARSEABLE": "ilegible",
}

_MONTHS_ES = (
    "ene", "feb", "mar", "abr", "may", "jun",
    "jul", "ago", "sep", "oct", "nov", "dic",
)

_FAVICON_DATA_URI = (
    "data:image/svg+xml,"
    "%3Csvg%20xmlns='http://www.w3.org/2000/svg'%20viewBox='0%200%2032%2032'%3E"
    "%3Crect%20width='32'%20height='32'%20fill='%23192823'/%3E"
    "%3Ccircle%20cx='16'%20cy='16'%20r='8.5'%20stroke='%23F4F3EC'%20stroke-width='2'/%3E"
    "%3Cpath%20d='M16%204v6M16%2022v6M4%2016h6M22%2016h6'%20stroke='%23D97757'%20stroke-width='2'%20stroke-linecap='round'/%3E"
    "%3Ccircle%20cx='16'%20cy='16'%20r='2.5'%20fill='%23F4F3EC'/%3E"
    "%3C/svg%3E"
)


def _svg_survey_symbol(kind: str) -> str:
    """Símbolos topográficos/cartográficos sin caja en trazo uniforme de 1.6px."""
    if kind == "benchmark":
        return (
            "<svg class='ico' width='15' height='15' viewBox='0 0 16 16' fill='none' aria-hidden='true'>"
            "<circle cx='8' cy='8' r='5.5' stroke='currentColor' stroke-width='1.6'/>"
            "<circle cx='8' cy='8' r='2.3' fill='currentColor'/>"
            "</svg>"
        )
    if kind == "station":
        return (
            "<svg class='ico' width='15' height='15' viewBox='0 0 16 16' fill='none' aria-hidden='true'>"
            "<path d='M8 2.3L13.8 12.7H2.2L8 2.3Z' stroke='currentColor' stroke-width='1.6' stroke-linejoin='round'/>"
            "<circle cx='8' cy='9.2' r='1.3' fill='currentColor'/>"
            "</svg>"
        )
    if kind == "partial":
        return (
            "<svg class='ico' width='15' height='15' viewBox='0 0 16 16' fill='none' aria-hidden='true'>"
            "<circle cx='8' cy='8' r='5.5' stroke='currentColor' stroke-width='1.6'/>"
            "<path d='M8 2.5A5.5 5.5 0 0 1 8 13.5Z' fill='currentColor'/>"
            "</svg>"
        )
    if kind == "cross":
        return (
            "<svg class='ico' width='15' height='15' viewBox='0 0 16 16' fill='none' aria-hidden='true'>"
            "<circle cx='8' cy='8' r='5.5' stroke='currentColor' stroke-width='1.6'/>"
            "<path d='M5.5 5.5L10.5 10.5M10.5 5.5L5.5 10.5' stroke='currentColor' stroke-width='1.6' stroke-linecap='round'/>"
            "</svg>"
        )
    return (
        "<svg class='ico' width='15' height='15' viewBox='0 0 16 16' fill='none' aria-hidden='true'>"
        "<path d='M2.5 6.2H13.5M2.5 9.8H13.5' stroke='currentColor' stroke-width='1.5' stroke-dasharray='2.4 2.2' stroke-linecap='round'/>"
        "</svg>"
    )


def _svg_mark(kind: str) -> str:
    if kind == "check":
        return (
            "<svg width='13' height='13' viewBox='0 0 14 14' fill='none' aria-hidden='true'>"
            "<path d='M2.6 7.3L5.4 10.1L11.4 3.9' stroke='currentColor' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'/>"
            "</svg>"
        )
    if kind == "alert":
        return (
            "<svg width='13' height='13' viewBox='0 0 14 14' fill='none' aria-hidden='true'>"
            "<path d='M7 2.6V7.6' stroke='currentColor' stroke-width='1.8' stroke-linecap='round'/>"
            "<circle cx='7' cy='10.6' r='1.15' fill='currentColor'/>"
            "</svg>"
        )
    if kind == "pause":
        return (
            "<svg width='13' height='13' viewBox='0 0 14 14' fill='none' aria-hidden='true'>"
            "<path d='M4.8 3.2V10.8M9.2 3.2V10.8' stroke='currentColor' stroke-width='1.8' stroke-linecap='round'/>"
            "</svg>"
        )
    if kind == "skip":
        return (
            "<svg width='13' height='13' viewBox='0 0 14 14' fill='none' aria-hidden='true'>"
            "<line x1='4.2' y1='7' x2='9.8' y2='7' stroke='#96927E' stroke-width='1.5' stroke-linecap='round'/>"
            "</svg>"
        )
    return (
        "<svg width='13' height='13' viewBox='0 0 14 14' fill='none' aria-hidden='true'>"
        "<path d='M3.6 3.6L10.4 10.4M10.4 3.6L3.6 10.4' stroke='currentColor' stroke-width='1.8' stroke-linecap='round'/>"
        "</svg>"
    )


_ICO_SORT = (
    "<svg class='ico sort-ico' width='11' height='11' viewBox='0 0 12 12' fill='none' aria-hidden='true'>"
    "<path class='sort-up' d='M3.2 4.6L6 1.8L8.8 4.6' stroke='currentColor' stroke-width='1.5' stroke-linecap='round' stroke-linejoin='round'/>"
    "<path class='sort-dn' d='M3.2 7.4L6 10.2L8.8 7.4' stroke='currentColor' stroke-width='1.5' stroke-linecap='round' stroke-linejoin='round'/>"
    "</svg>"
)

_ICO_ARROW_R = (
    "<svg class='ico' width='13' height='13' viewBox='0 0 16 16' fill='none' aria-hidden='true'>"
    "<path d='M3.2 8H12.8M9.2 4.4L12.8 8L9.2 11.6' stroke='currentColor' stroke-width='1.65' stroke-linecap='round' stroke-linejoin='round'/>"
    "</svg>"
)

_ICO_ARROW_L = (
    "<svg class='ico' width='13' height='13' viewBox='0 0 16 16' fill='none' aria-hidden='true'>"
    "<path d='M12.8 8H3.2M6.8 4.4L3.2 8L6.8 11.6' stroke='currentColor' stroke-width='1.65' stroke-linecap='round' stroke-linejoin='round'/>"
    "</svg>"
)

_ICO_ARROW_UR = (
    "<svg class='ico' width='12' height='12' viewBox='0 0 16 16' fill='none' aria-hidden='true'>"
    "<path d='M4.8 11.2L11.2 4.8M6.2 4.8H11.2V9.8' stroke='currentColor' stroke-width='1.65' stroke-linecap='round' stroke-linejoin='round'/>"
    "</svg>"
)

_ICO_CHEVRON = (
    "<svg class='ico chev-ico' width='14' height='14' viewBox='0 0 16 16' fill='none' aria-hidden='true'>"
    "<path d='M4 6L8 10L12 6' stroke='currentColor' stroke-width='1.7' stroke-linecap='round' stroke-linejoin='round'/>"
    "</svg>"
)

_ICO_RETICLE = (
    "<svg class='ico reticle-ico' width='12' height='12' viewBox='0 0 12 12' fill='none' aria-hidden='true'>"
    "<path d='M2 6H9.5M6.5 3L9.5 6L6.5 9' stroke='currentColor' stroke-width='1.7' stroke-linecap='round' stroke-linejoin='round'/>"
    "</svg>"
)


def _format_utc_es(iso_str: str) -> str:
    try:
        dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        return f"{dt.day:02d} {_MONTHS_ES[dt.month - 1]} {dt.year}, {dt.hour:02d}:{dt.minute:02d} UTC"
    except ValueError:
        return iso_str


def _citation_label_es(key: str) -> str:
    if key.startswith("faltante:"):
        raw = key.split(":", 1)[1]
        return f"Faltante: {FIELD_LABELS_ES.get(raw, raw)}"
    return FIELD_LABELS_ES.get(key, key).capitalize()


def _decision_sort_key(dec: DecisionRecord) -> tuple[int, int, Decimal, str]:
    rank_val = dec.rank if dec.rank is not None else 9999
    price_val = dec.normalized_price_usd if dec.normalized_price_usd is not None else Decimal("999999999999")
    return (_STATUS_PRIORITY.get(dec.status, 9), rank_val, price_val, dec.quote_label)


def _price_cell(dec: DecisionRecord) -> str:
    text = usd(dec.normalized_price_usd)
    if dec.original_price_display and not dec.original_price_display.startswith("USD"):
        if dec.exchange_rate_applied is not None:
            text += f" ({dec.original_price_display} × {es_num(dec.exchange_rate_applied, 2)})"
        elif dec.status != QuoteStatus.DUPLICATE:
            text += f" ({dec.original_price_display}, sin tasa)"
    return text


def _price_sub_html(dec: DecisionRecord) -> str:
    e = html.escape
    if dec.status == QuoteStatus.DUPLICATE:
        return f"Copia <span class='mono'>SHA-256</span> de {e(dec.duplicate_of or 'original')}"
    if dec.original_price_display and not dec.original_price_display.startswith("USD"):
        if dec.exchange_rate_applied is not None:
            return f"<span class='mono'>{e(dec.original_price_display)} × {e(es_num(dec.exchange_rate_applied, 2))}</span>"
        return f"{e(dec.original_price_display)} (sin tasa)"
    if dec.usd_per_kw_cop is not None:
        return f"<span class='mono'>{e(usd(dec.usd_per_kw_cop))}</span>/kW COP"
    if dec.status == QuoteStatus.HOLD_TECHNICAL_AMBIGUITY:
        return "Sin kW COP"
    return ""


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


def _delta_info(dec: DecisionRecord, baseline: DecisionRecord | None) -> tuple[str, str, float]:
    """Calcula el diferencial económico frente a la oferta de referencia (#1)."""
    if dec.status == QuoteStatus.DUPLICATE or dec.normalized_price_usd is None or baseline is None or baseline.normalized_price_usd is None:
        return ("—", "muted", 9e15)
    if dec.quote_label == baseline.quote_label:
        return ("Base #1", "ok", 0.0)
    diff = dec.normalized_price_usd - baseline.normalized_price_usd
    star = "*" if dec.status == QuoteStatus.HOLD_TECHNICAL_AMBIGUITY else ""
    if diff < 0:
        tone = "hold" if dec.status == QuoteStatus.HOLD_TECHNICAL_AMBIGUITY else "ok"
        return (f"−{usd(abs(diff))}{star}", tone, float(diff))
    if diff > 0:
        return (f"+{usd(diff)}{star}", "warn" if dec.status == QuoteStatus.OBSERVED_MISSING_DATA else "muted", float(diff))
    return (f"USD 0{star}", "muted", 0.0)


def _datum_scale_svg(
    dec: DecisionRecord,
    baseline: DecisionRecord | None,
    domain_min: Decimal | None,
    domain_max: Decimal | None,
) -> str:
    """Regla de escala cartográfica calibrada sobre el datum #1 con achurado SVG para ahorro retenido."""
    w = 112.0
    if (
        dec.status == QuoteStatus.DUPLICATE
        or dec.normalized_price_usd is None
        or baseline is None
        or baseline.normalized_price_usd is None
        or domain_min is None
        or domain_max is None
        or domain_max <= domain_min
    ):
        return (
            "<svg class='datum-ruler' width='112' height='11' viewBox='0 0 112 11' fill='none' aria-hidden='true'>"
            "<line x1='1' y1='6' x2='111' y2='6' stroke='#B8B4A0' stroke-width='1.2' stroke-dasharray='3 3'/>"
            "</svg>"
        )

    span = float(domain_max - domain_min)
    base_x = max(8.0, min(w - 6.0, ((float(baseline.normalized_price_usd - domain_min)) / span) * (w - 8.0) + 4.0))
    val_x = max(6.0, min(w - 2.0, ((float(dec.normalized_price_usd - domain_min)) / span) * (w - 8.0) + 4.0))

    if dec.quote_label == baseline.quote_label:
        fill_svg = f"<rect x='1' y='3.5' width='{val_x - 1:.1f}' height='4' fill='#0D5C48'/>"
    elif val_x < base_x:
        # Oferta menor que #1 (p. ej. retenida en aclaración): barra sólida + tramo achurado de ahorro en juego
        bar_color = "#9E3818" if dec.status == QuoteStatus.HOLD_TECHNICAL_AMBIGUITY else "#0D5C48"
        gap_w = max(1.5, base_x - val_x)
        fill_svg = (
            f"<rect x='1' y='3.5' width='{val_x - 1:.1f}' height='4' fill='{bar_color}'/>"
            f"<rect x='{val_x:.1f}' y='2.8' width='{gap_w:.1f}' height='5.4' fill='url(#hatch-hold)' stroke='{bar_color}' stroke-width='0.7'/>"
        )
    else:
        over_w = max(1.5, val_x - base_x)
        over_color = "#7C4A08" if dec.status == QuoteStatus.OBSERVED_MISSING_DATA else "#525E58"
        fill_svg = (
            f"<rect x='1' y='3.5' width='{base_x - 1:.1f}' height='4' fill='#6B756E'/>"
            f"<rect x='{base_x:.1f}' y='3.0' width='{over_w:.1f}' height='5' fill='{over_color}'/>"
        )

    return (
        "<svg class='datum-ruler' width='112' height='11' viewBox='0 0 112 11' fill='none' aria-hidden='true'>"
        "<line x1='1' y1='5.5' x2='111' y2='5.5' stroke='#CFCBB8' stroke-width='1'/>"
        "<line x1='1' y1='3' x2='1' y2='8' stroke='#9E9A87' stroke-width='1'/>"
        "<line x1='56' y1='4' x2='56' y2='7' stroke='#C2BEA9' stroke-width='1'/>"
        "<line x1='111' y1='3' x2='111' y2='8' stroke='#9E9A87' stroke-width='1'/>"
        f"{fill_svg}"
        f"<line x1='{base_x:.1f}' y1='0.8' x2='{base_x:.1f}' y2='10.2' stroke='#16201C' stroke-width='1.5'/>"
        "</svg>"
    )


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


def _build_source_docs_html(
    decisions_sorted: list[DecisionRecord],
    source_texts: dict[str, str] | None,
) -> str:
    e = html.escape
    if not source_texts:
        return (
            "<div class='empty-folio'>"
            "<p>No se adjuntaron textos fuente locales en esta generación. Ejecuta el pipeline sobre un directorio de cotizaciones para inspeccionar los documentos originales línea por línea.</p>"
            "</div>"
        )

    decision_by_file = {d.source_file: d for d in decisions_sorted}
    cited_lines_by_file: dict[str, set[int]] = {}
    for d in decisions_sorted:
        s = cited_lines_by_file.setdefault(d.source_file, set())
        for ref in d.source_citations.values():
            if ref.line_number is not None:
                s.add(ref.line_number)

    ordered_files = [d.source_file for d in decisions_sorted if d.source_file in source_texts]
    for fname in sorted(source_texts):
        if fname not in ordered_files:
            ordered_files.append(fname)

    sheets: list[str] = []
    for fname in ordered_files:
        raw_text = source_texts[fname]
        dec = decision_by_file.get(fname)
        sha_full = dec.document_sha256 if dec else ""
        sha_short = sha_full[:16] if sha_full else "—"
        if dec and dec.duplicate_of:
            status_html = f"<span class='st-mark tone-dup'>{_svg_survey_symbol('parallel')}<span>Copia exacta de {e(dec.duplicate_of)}</span></span>"
        elif dec:
            st_label, tone, sym_kind = _STATUS_INFO[dec.status]
            status_html = f"<span class='st-mark tone-{tone}'>{_svg_survey_symbol(sym_kind)}<span>{e(st_label)}</span></span>"
        else:
            status_html = ""

        cited = cited_lines_by_file.get(fname, set())
        line_rows: list[str] = []
        for idx, line in enumerate(raw_text.splitlines(), start=1):
            is_cited = idx in cited
            cls = "src-line cited" if is_cited else "src-line"
            dot = "<span class='ln-dot' aria-hidden='true'></span>" if is_cited else ""
            aria = f" aria-label='Línea citada {idx}'" if is_cited else ""
            line_rows.append(
                f"<div class='{cls}' id='fullsrc-{e(fname)}-L{idx}' data-file='{e(fname)}' data-line='{idx}'{aria}>"
                f"<span class='ln'>{dot}{idx:02d}</span>"
                f"<span class='lc'>{e(line) if line else ' '}</span>"
                f"</div>"
            )
        copy_sha_btn = (
            f"<button type='button' class='text-action mono' data-copy-sha='{e(sha_full)}' title='Copiar SHA-256 completo'>"
            f"<span>SHA-256 {e(sha_short)}…</span></button>"
            if sha_full
            else ""
        )
        inspect_btn = (
            f"<button type='button' class='text-action' data-jump-offer='{e(dec.quote_label)}'><span>Abrir en inspector</span>{_ICO_ARROW_R}</button>"
            if dec
            else ""
        )
        sheets.append(
            f"<article class='src-sheet' id='doc-{e(fname)}' data-search='{e((fname + ' ' + raw_text).lower())}'>"
            f"<div class='src-head'>"
            f"<div class='src-head-main'><h3 class='file-title'>{e(fname)}</h3>{status_html}</div>"
            f"<div class='src-head-actions'>{copy_sha_btn}{inspect_btn}</div>"
            f"</div>"
            f"<div class='src-body'>{''.join(line_rows)}</div>"
            f"</article>"
        )
    return f"<div class='src-grid' id='src-grid'>{''.join(sheets)}</div>"


def render_html_report(
    result: EvaluationResult,
    source_texts: dict[str, str] | None = None,
    demo_mode: bool | None = None,
) -> str:
    """Genera un folio HTML autocontenido sin tarjetas flotantes ni sopa de badges (Folio Cartográfico)."""
    rfq = result.rfq
    e = html.escape
    has_sources = bool(source_texts)
    is_demo = demo_mode if demo_mode is not None else ("FICTICIO" in rfq.rfq_id.upper())

    decisions_sorted = sorted(result.decisions, key=_decision_sort_key)
    draft_by_label = {dr.quote_label: dr for dr in result.drafts}

    eligible_bids = [d for d in decisions_sorted if d.status == QuoteStatus.ELIGIBLE]
    ranked_bids = [d for d in decisions_sorted if d.rank is not None]
    baseline = eligible_bids[0] if eligible_bids else (ranked_bids[0] if ranked_bids else None)

    # Dominio de precios para la regla de escala cartográfica (sin hardcodeos)
    priced_vals = [
        d.normalized_price_usd
        for d in decisions_sorted
        if d.status != QuoteStatus.DUPLICATE and d.normalized_price_usd is not None
    ]
    domain_min: Decimal | None = None
    domain_max: Decimal | None = None
    if priced_vals:
        min_p = min(priced_vals)
        max_p = max(priced_vals)
        if max_p == min_p:
            domain_min = min_p * Decimal("0.80")
            domain_max = max_p * Decimal("1.10")
        elif (max_p - min_p) / max_p < Decimal("0.38"):
            pad = (max_p - min_p) * Decimal("0.45")
            domain_min = max(Decimal("0"), min_p - pad)
            domain_max = max_p + (pad * Decimal("0.45"))
        else:
            domain_min = Decimal("0")
            domain_max = max_p * Decimal("1.06")

    # Ahorro económico potencial en ofertas retenidas u observadas más baratas que la #1
    held_cheaper: DecisionRecord | None = None
    savings_amount: Decimal | None = None
    if baseline and baseline.normalized_price_usd is not None:
        contenders = [
            d for d in decisions_sorted
            if d.status in (QuoteStatus.HOLD_TECHNICAL_AMBIGUITY, QuoteStatus.OBSERVED_MISSING_DATA)
            and d.normalized_price_usd is not None
            and d.normalized_price_usd < baseline.normalized_price_usd
        ]
        if contenders:
            held_cheaper = min(contenders, key=lambda x: x.normalized_price_usd or Decimal("999999999"))
            savings_amount = baseline.normalized_price_usd - (held_cheaper.normalized_price_usd or Decimal("0"))

    if baseline and baseline.status == QuoteStatus.ELIGIBLE:
        verdict_title = f"Adjudicable hoy: Oferta {baseline.quote_label} — {usd(baseline.normalized_price_usd)}"
        verdict_bits = ["Completa"]
        if baseline.delivery_days is not None:
            verdict_bits.append(f"Entrega {baseline.delivery_days} días")
        if baseline.warranty_months is not None:
            verdict_bits.append(f"Garantía {baseline.warranty_months} meses")
        verdict_tag = " · ".join(verdict_bits)
        verdict_tone = "ok"
        verdict_sym = "benchmark"
    elif baseline:
        verdict_title = f"Referencia preliminar: Oferta {baseline.quote_label} — {usd(baseline.normalized_price_usd)}"
        verdict_tag, verdict_tone, verdict_sym = _STATUS_INFO[baseline.status]
    else:
        verdict_title = "Sin oferta adjudicable hoy — requiere aclaraciones"
        verdict_tag, verdict_tone, verdict_sym = ("Revisión técnica requerida", "hold", "station")

    summary_parts: list[str] = []
    if held_cheaper is not None and savings_amount is not None:
        lead_note = ""
        if baseline and baseline.delivery_days is not None and held_cheaper.delivery_days is not None:
            diff_d = baseline.delivery_days - held_cheaper.delivery_days
            if diff_d > 0:
                lead_note = f" y {diff_d} días más rápida"
        pwr_txt = held_cheaper.reported_power_display or "potencia sin régimen"
        summary_parts.append(
            f"<strong>Oferta {e(held_cheaper.quote_label)}</strong> cotiza "
            f"<span class='mono tone-hold strong'>{e(usd(savings_amount))}</span> menos{e(lead_note)}, "
            f"pero declaró <span class='mono'>{e(pwr_txt)}</span> sin equivalencia verificada a "
            f"<span class='mono'>{e(rfq.required_power_unit)} {e(rfq.required_power_regime)}</span>."
        )
    observed_others = [
        d for d in decisions_sorted
        if d.status == QuoteStatus.OBSERVED_MISSING_DATA and (held_cheaper is None or d.quote_label != held_cheaper.quote_label)
    ]
    for obs in observed_others[:2]:
        miss_names = ", ".join(FIELD_LABELS_ES.get(m.field, m.field) for m in obs.missing) or "datos comerciales"
        summary_parts.append(
            f"<strong>Oferta {e(obs.quote_label)}</strong> cumple potencia "
            f"(<span class='mono'>{e(usd(obs.normalized_price_usd))}</span>) y solo requiere confirmar {e(miss_names)}."
        )
    dups = [d for d in decisions_sorted if d.status == QuoteStatus.DUPLICATE]
    if dups:
        dup_list = ", ".join(f"<span class='mono'>{e(d.quote_label)}</span> (copia de {e(d.duplicate_of or '')})" for d in dups)
        summary_parts.append(f"Descartada por duplicado <span class='mono'>SHA-256</span>: {dup_list}.")
    if not summary_parts:
        summary_parts.append(e(result.recommendation))
    summary_html = " ".join(summary_parts)

    # Cifras de marginalia ejecutiva (tabla plana de 3 filas, cero tarjetas KPI)
    if held_cheaper is not None and savings_amount is not None:
        kpi1_label = "Diferencial en aclaración"
        kpi1_val = f"−{usd(savings_amount)}"
        kpi1_tone = "hold"
        kpi1_sub = f"Oferta {held_cheaper.quote_label}" + (f" · plazo {held_cheaper.delivery_days} días" if held_cheaper.delivery_days is not None else "")
    else:
        kpi1_label = "Umbral normativo"
        kpi1_val = f"≥ {es_num(rfq.required_power_value)} {rfq.required_power_unit} {rfq.required_power_regime}"
        kpi1_tone = "ink"
        kpi1_sub = "ISO 8528-1 sin interpolación"

    dup_count = sum(1 for d in decisions_sorted if d.status == QuoteStatus.DUPLICATE)
    kpi2_sub = (
        f"{dup_count} copia filtrada por SHA-256"
        if dup_count == 1
        else f"{dup_count} copias filtradas por SHA-256" if dup_count > 1 else "Sin copias detectadas"
    )
    pending_count = len(result.pending_approvals)
    draft_count = len(result.drafts)
    kpi3_sub = (
        f"{draft_count} borrador{'es' if draft_count != 1 else ''} aislado{'s' if draft_count != 1 else ''} · sin SMTP"
        if draft_count
        else "Sin consultas pendientes"
    )

    fx_parts = [
        f"1 {curr} = {es_num(rate, 2)} {rfq.target_currency}"
        for curr, rate in rfq.exchange_rates_to_usd.items()
        if curr != rfq.target_currency
    ]
    fx_label = ", ".join(fx_parts) if fx_parts else f"Solo {rfq.target_currency}"
    formatted_utc = _format_utc_es(result.generated_at_utc)

    bucket_counts = {"ALL": len(decisions_sorted), "ELIGIBLE": 0, "ACTION": 0, "EXCLUDED": 0}
    for d in decisions_sorted:
        b = _STATUS_BUCKET.get(d.status, "EXCLUDED")
        bucket_counts[b] += 1

    default_offer_label = decisions_sorted[0].quote_label if decisions_sorted else ""

    table_rows: list[str] = []
    mobile_bands: list[str] = []
    ui_decisions: list[dict[str, object]] = []

    for idx, d in enumerate(decisions_sorted):
        st_label, tone, sym_kind = _STATUS_INFO[d.status]
        bucket = _STATUS_BUCKET.get(d.status, "EXCLUDED")
        delta_txt, delta_tone, delta_num = _delta_info(d, baseline)
        ruler_svg = _datum_scale_svg(d, baseline, domain_min, domain_max)
        price_sub = _price_sub_html(d)
        warranty_txt = _warranty_cell(d)
        is_sel = d.quote_label == default_offer_label
        is_dup = d.status == QuoteStatus.DUPLICATE

        if d.status == QuoteStatus.DUPLICATE:
            pwr_sub = f"Duplicado de {d.duplicate_of}"
        elif d.comparable_power_kw_cop is not None:
            excess = d.comparable_power_kw_cop - rfq.required_power_value
            pwr_sub = f"Cumple (+{es_num(excess)} {rfq.required_power_unit})" if excess > 0 else f"Cumple ≥ {es_num(rfq.required_power_value)}"
        elif d.status == QuoteStatus.REJECTED_UNDER_SPEC:
            pwr_sub = f"Bajo mínimo ({es_num(rfq.required_power_value)})"
        else:
            pwr_sub = "No comparable"

        short_st_label = {
            QuoteStatus.ELIGIBLE: "Elegible",
            QuoteStatus.OBSERVED_MISSING_DATA: "Falta dato",
            QuoteStatus.HOLD_TECHNICAL_AMBIGUITY: "Aclarar kW",
            QuoteStatus.REJECTED_UNDER_SPEC: "Bajo mínimo",
            QuoteStatus.DUPLICATE: "Duplicado",
            QuoteStatus.BLOCKED_ERROR: "Bloqueada",
        }[d.status]

        rule_items_js: list[dict[str, str]] = []
        checks_by_id = {chk.rule_id: chk for chk in d.rule_checks}
        for chk in d.rule_checks:
            r_title, r_short = _RULE_TITLES_ES.get(chk.rule_id, (chk.rule_id, chk.rule_id[:1]))
            out_label, out_tone, out_mark = _OUTCOME_META[chk.outcome]
            rule_items_js.append({
                "rule_id": chk.rule_id,
                "title": r_title,
                "short": r_short,
                "outcome_label": out_label,
                "tone": out_tone,
                "mark": out_mark,
                "detail": chk.detail,
            })

        rule_marks_html: list[str] = []
        for slot_id in ("R-DUP-001", "R-CMP-001", "R-CUR-001", "R-PWR-001"):
            chk = checks_by_id.get(slot_id)
            if chk is None and slot_id == "R-CMP-001":
                chk = checks_by_id.get("R-EXT-001")
            if chk is not None:
                r_title, _ = _RULE_TITLES_ES.get(chk.rule_id, (chk.rule_id, chk.rule_id[:1]))
                out_label, out_tone, out_mark = _OUTCOME_META[chk.outcome]
                rule_marks_html.append(
                    f"<span class='rule-mark tone-{out_tone}' role='img' aria-label='{e(r_title)}: {e(out_label)}' "
                    f"title='{e(chk.rule_id)} · {e(r_title)}: {e(out_label)} — {e(chk.detail)}'>"
                    f"{_svg_mark(out_mark)}</span>"
                )
            else:
                r_title, _ = _RULE_TITLES_ES[slot_id]
                rule_marks_html.append(
                    f"<span class='rule-mark tone-dup' role='img' aria-label='{e(r_title)}: No evaluada' "
                    f"title='{e(slot_id)} · {e(r_title)}: No evaluada por descarte previo'>"
                    f"{_svg_mark('skip')}</span>"
                )

        cites_js: list[dict[str, object]] = []
        first_focus_line: int | None = None
        for k, ref in d.source_citations.items():
            if first_focus_line is None and ref.line_number is not None:
                first_focus_line = ref.line_number
            if (d.status == QuoteStatus.HOLD_TECHNICAL_AMBIGUITY and k == "power") or k.startswith("faltante:"):
                if ref.line_number is not None:
                    first_focus_line = ref.line_number
            cites_js.append({
                "key": k,
                "label": _citation_label_es(k),
                "file_name": ref.file_name,
                "line_number": ref.line_number,
                "raw_excerpt": ref.raw_excerpt,
            })

        rank_str = f"#{d.rank}" if d.rank is not None else "—"
        sel_cls = " selected" if is_sel else ""
        dup_cls = " is-dup" if is_dup else ""
        has_price = (not is_dup) and (d.normalized_price_usd is not None)
        has_deliv = (not is_dup) and (d.delivery_days is not None)
        price_num = float(d.normalized_price_usd) if has_price and d.normalized_price_usd is not None else 9e15
        unit_num = float(d.usd_per_kw_cop) if (not is_dup) and d.usd_per_kw_cop is not None else 9e15
        deliv_num = d.delivery_days if has_deliv and d.delivery_days is not None else 999999
        deliv_txt = f"{d.delivery_days} días" if d.delivery_days is not None else "—"
        code_meta = f"{d.quote_code} · " if d.quote_code else ""

        warr_short = (
            f"Gar. {d.warranty_months}\u00a0meses"
            if d.warranty_months is not None
            else f"Gar. {_warranty_cell(d).lower()}"
        )

        price_sub_html = f"<div class='cell-sub'>{price_sub}</div>" if price_sub else ""
        price_sub_span = f"<span class='cell-sub'>{price_sub}</span>" if price_sub else ""

        table_rows.append(
            f"<tr class='cmp-row{sel_cls}{dup_cls}' data-offer='{e(d.quote_label)}' data-bucket='{e(bucket)}' "
            f"data-status='{e(d.status.value)}' data-is-dup='{'1' if is_dup else '0'}' "
            f"data-has-price='{'1' if has_price else '0'}' data-has-delivery='{'1' if has_deliv else '0'}' "
            f"data-sort-priority='{idx}' data-sort-price='{price_num}' "
            f"data-sort-delta='{delta_num}' data-sort-unit='{unit_num}' data-sort-delivery='{deliv_num}'>"
            f"<td class='col-offer'>"
            f"<div class='offer-cell'>"
            f"<span class='rank-num mono'>{rank_str}</span>"
            f"{_ICO_RETICLE}"
            f"<div class='offer-id'>"
            f"<button type='button' class='offer-btn' data-select-offer='{e(d.quote_label)}' data-open-drawer='1' aria-pressed='{'true' if is_sel else 'false'}'>"
            f"Oferta {e(d.quote_label)}</button>"
            f"<div class='cell-sub'>{e(d.supplier_name)} · {e(warr_short)}</div>"
            f"</div></div></td>"
            f"<td class='nowrap'><span class='st-mark tone-{tone}' title='{e(st_label)}'>{_svg_survey_symbol(sym_kind)}<span>{e(short_st_label)}</span></span></td>"
            f"<td class='nowrap'><div class='mono strong'>{e(d.reported_power_display or '—')}</div><div class='cell-sub'>{e(pwr_sub)}</div></td>"
            f"<td class='r nowrap'><div class='mono strong'>{e(usd(d.normalized_price_usd))}</div>"
            f"{price_sub_html}</td>"
            f"<td class='r nowrap'><div class='scale-cell'>"
            f"<div class='mono strong tone-{delta_tone}'>{e(delta_txt)}</div>"
            f"{ruler_svg}"
            f"<div class='cell-sub'>Plazo: <span class='mono'>{e(deliv_txt)}</span></div>"
            f"</div></td>"
            f"<td class='c nowrap'><div class='rule-strip'>{''.join(rule_marks_html)}</div></td>"
            f"</tr>"
        )

        mobile_bands.append(
            f"<article class='m-band{sel_cls}{dup_cls}' data-offer='{e(d.quote_label)}' data-bucket='{e(bucket)}' data-status='{e(d.status.value)}'>"
            f"<div class='m-band-head'>"
            f"<div class='m-band-id'><span class='rank-num mono'>{rank_str}</span>"
            f"<div><div class='m-title'>Oferta {e(d.quote_label)} · {e(d.supplier_name)}</div>"
            f"<div class='cell-sub mono'>{e(code_meta)}{e(d.source_file)}</div></div></div>"
            f"<span class='st-mark tone-{tone}'>{_svg_survey_symbol(sym_kind)}<span>{e(short_st_label)}</span></span>"
            f"</div>"
            f"<div class='m-grid'>"
            f"<div><span class='m-lbl'>Precio USD</span><strong class='mono'>{e(usd(d.normalized_price_usd))}</strong>"
            f"{price_sub_span}</div>"
            f"<div><span class='m-lbl'>Escala vs #1</span><strong class='mono tone-{delta_tone}'>{e(delta_txt)}</strong>{ruler_svg}</div>"
            f"<div><span class='m-lbl'>Potencia</span><strong class='mono'>{e(d.reported_power_display or '—')}</strong><span class='cell-sub'>{e(pwr_sub)}</span></div>"
            f"<div><span class='m-lbl'>Plazo y garantía</span><strong class='mono'>{e(deliv_txt)}</strong><span class='cell-sub'>{e(warranty_txt)}</span></div>"
            f"</div>"
            f"<div class='m-band-foot'>"
            f"<div class='rule-strip'>{''.join(rule_marks_html)}</div>"
            f"<button type='button' class='btn m-inspect-btn' data-select-offer='{e(d.quote_label)}' data-open-drawer='1'><span>Auditar evidencia</span>{_ICO_ARROW_R}</button>"
            f"</div></article>"
        )

        context_note = ""
        if d.status == QuoteStatus.HOLD_TECHNICAL_AMBIGUITY:
            context_note = (
                f"Norma ISO 8528-1: no se interpola factor de potencia entre "
                f"{d.reported_power_display or 'la unidad reportada'} y el umbral "
                f"{es_num(rfq.required_power_value)} {rfq.required_power_unit} {rfq.required_power_regime}. "
                f"Retenida hasta confirmación escrita del proveedor."
            )
        elif d.status == QuoteStatus.DUPLICATE:
            dup_reason = "copia exacta byte a byte (mismo SHA-256)" if d.duplicate_type == "EXACT_DOCUMENT" else "contenido comercial equivalente"
            context_note = f"Excluida del ranking por ser {dup_reason} de Oferta {d.duplicate_of}. Permanece íntegra en el registro."
        elif d.status == QuoteStatus.OBSERVED_MISSING_DATA:
            context_note = "Cumple potencia mínima, pero requiere confirmar antecedentes faltantes vía consulta HITL antes de adjudicar."

        dr = draft_by_label.get(d.quote_label)
        ui_decisions.append({
            "quote_label": d.quote_label,
            "supplier_name": d.supplier_name,
            "quote_code": d.quote_code or "",
            "source_file": d.source_file,
            "sha256": d.document_sha256,
            "fingerprint": d.content_fingerprint,
            "status": d.status.value,
            "status_label": st_label,
            "tone": tone,
            "symbol": sym_kind,
            "rank": d.rank,
            "rationale": d.rationale,
            "context_note": context_note,
            "reported_power": d.reported_power_display or "—",
            "comparable_power": _comparable_cell(d),
            "price_usd": usd(d.normalized_price_usd),
            "price_sub": price_sub,
            "delta_txt": delta_txt,
            "delta_tone": delta_tone,
            "delivery_txt": deliv_txt,
            "warranty_txt": warranty_txt,
            "notes_txt": _notes_cell(d),
            "rules": rule_items_js,
            "citations": cites_js,
            "focus_line": first_focus_line,
            "has_draft": dr is not None,
            "draft": (
                {
                    "draft_id": dr.draft_id,
                    "supplier_name": dr.supplier_name,
                    "quote_label": dr.quote_label,
                    "subject": dr.subject,
                    "body": dr.body,
                }
                if dr is not None
                else None
            ),
        })

    # Cola de gobernanza plana (sin cajas ni badges; tachado directo al aprobar)
    gov_items: list[str] = []
    for act in result.pending_approvals:
        has_dr = act.quote_label in draft_by_label
        target_tab = "draft" if has_dr else "rules"
        cta_txt = f"Abrir borrador {act.quote_label}" if has_dr else f"Ver respaldo {act.quote_label}"
        gov_items.append(
            f"<div class='gov-row' data-gov-id='{e(act.action_id)}'>"
            f"<label class='gov-check'>"
            f"<input type='checkbox' class='gov-cb' data-gov-check='{e(act.action_id)}' aria-label='Marcar {e(act.action_id)} como revisada'/>"
            f"<span class='gov-code mono'>{e(act.action_id)}</span>"
            f"</label>"
            f"<div class='gov-main'>"
            f"<strong class='gov-owner'>{e(act.owner_role)}:</strong> <span class='gov-text'>{e(act.summary)}</span>"
            f"</div>"
            f"<button type='button' class='text-action gov-cta' data-select-offer='{e(act.quote_label)}' data-inspector-tab='{target_tab}' data-open-drawer='1'><span>{e(cta_txt)}</span>{_ICO_ARROW_R}</button>"
            f"</div>"
        )
    gov_html = "".join(gov_items) or "<p class='muted'>Sin acciones de aprobación pendientes.</p>"

    method_notes: list[str] = [
        f"<strong>Potencia ISO 8528-1:</strong> umbral mínimo <span class='mono'>≥ {e(es_num(rfq.required_power_value))} {e(rfq.required_power_unit)} {e(rfq.required_power_regime)}</span>. No se convierten unidades ni regímenes distintos sin ficha del fabricante.",
        f"<strong>Normalización cambiaria:</strong> <span class='mono'>{e(fx_label)}</span> ({e(rfq.exchange_rate_note or 'tasa configurada en la RFQ')}), calculada con aritmética exacta <span class='mono'>Decimal</span>.",
        f"<strong>Deduplicación y trazabilidad:</strong> cada documento recibe huella <span class='mono'>SHA-256</span> y cita de archivo y línea antes de ordenar por prioridad de decisión (completas → menor precio total → menor plazo; <span class='mono'>USD/kW</span> es informativo).",
    ]

    warnings_html = ""
    if result.warnings:
        warnings_html = (
            "<section class='warn-band' role='alert'>"
            "<h3>Advertencias de ejecución</h3><ul>"
            + "".join(f"<li>{e(w)}</li>" for w in result.warnings)
            + "</ul></section>"
        )

    default_insp = ui_decisions[0] if ui_decisions else None
    if default_insp:
        insp_init_title = f"Oferta {default_insp['quote_label']} · {default_insp['supplier_name']}"
        insp_init_badge = (
            f"<span class='st-mark tone-{default_insp['tone']}'>"
            f"{_svg_survey_symbol(str(default_insp['symbol']))}"
            f"<span>{e(str(default_insp['status_label']))}</span></span>"
        )
        insp_init_meta = f"{default_insp['source_file']} · SHA-256 {str(default_insp['sha256'])[:16]}…"
    else:
        insp_init_title = "Folio de evidencia"
        insp_init_badge = ""
        insp_init_meta = "Selecciona una oferta para auditar."

    # Primary CTA in executive band
    if held_cheaper and held_cheaper.quote_label in draft_by_label:
        exec_primary_cta = (
            f"<button type='button' class='btn primary' id='btn-exec-primary' data-select-offer='{e(held_cheaper.quote_label)}' "
            f"data-inspector-tab='draft' data-open-drawer='1'><span>Revisar aclaración de Oferta {e(held_cheaper.quote_label)}</span>{_ICO_ARROW_R}</button>"
        )
        exec_secondary_cta = (
            f"<button type='button' class='text-action' data-select-offer='{e(baseline.quote_label)}' "
            f"data-inspector-tab='rules' data-open-drawer='1'><span>Ver respaldo de Oferta {e(baseline.quote_label)}</span>{_ICO_ARROW_R}</button>"
            if baseline
            else ""
        )
    elif baseline:
        exec_primary_cta = (
            f"<button type='button' class='btn primary' id='btn-exec-primary' data-select-offer='{e(baseline.quote_label)}' "
            f"data-inspector-tab='rules' data-open-drawer='1'><span>Auditar respaldo de Oferta {e(baseline.quote_label)}</span>{_ICO_ARROW_R}</button>"
        )
        exec_secondary_cta = ""
    else:
        exec_primary_cta = ""
        exec_secondary_cta = ""

    print_audit_blocks: list[str] = []
    for d in decisions_sorted:
        st_label, _, _ = _STATUS_INFO[d.status]
        r_lines = "".join(
            f"<li><strong>{e(c.rule_id)}</strong> [{e(_OUTCOME_META[c.outcome][0])}] — {e(c.detail)}</li>"
            for c in d.rule_checks
        )
        c_lines = "".join(
            f"<li><strong>{e(_citation_label_es(k))}</strong> ({e(ref.file_name)}:L{ref.line_number}) «{e(ref.raw_excerpt)}»</li>"
            for k, ref in d.source_citations.items()
        )
        print_audit_blocks.append(
            f"<div class='print-offer'><h3>Oferta {e(d.quote_label)} — {e(d.supplier_name)} ({e(st_label)})</h3>"
            f"<p>{e(d.rationale)}</p>"
            f"<p class='mono'>Archivo: {e(d.source_file)} · SHA-256: {e(d.document_sha256)}</p>"
            f"<ul>{r_lines}</ul><ul>{c_lines}</ul></div>"
        )

    source_docs_html = _build_source_docs_html(decisions_sorted, source_texts)
    audit_json_raw = result.model_dump_json(indent=2)
    audit_json_safe = audit_json_raw.replace("</", "<\\/")
    sources_json_safe = json.dumps(source_texts or {}, ensure_ascii=False).replace("</", "<\\/")
    ui_meta_safe = json.dumps(
        {
            "rfq_id": rfq.rfq_id,
            "default_offer": default_offer_label,
            "decisions": ui_decisions,
            "has_sources": has_sources,
        },
        ensure_ascii=False,
    ).replace("</", "<\\/")

    sources_view_btn = (
        f"<button type='button' class='view-tab' role='tab' id='vtab-fuentes' aria-selected='false' aria-controls='view-fuentes' tabindex='-1' data-view='fuentes'>"
        f"Fuentes ({len(source_texts or {})})</button>"
        if has_sources
        else ""
    )

    footer_right = (
        "<span>Caso demostrativo ficticio · "
        "<a href='https://github.com/berriosb/quote-evaluator' target='_blank' rel='noopener'>GitHub</a> · "
        "<a href='https://github.com/berriosb/quote-evaluator/blob/main/docs/DECISIONES.md' target='_blank' rel='noopener'>Seguridad y arquitectura</a></span>"
        if is_demo
        else f"<span class='mono'>Motor {e(result.extractor_mode)} · LLM: {result.llm_calls_made} (caché {result.llm_cache_hits}) · Costo IA: USD {e(str(result.estimated_total_llm_cost_usd))}</span>"
    )

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Quote Evaluator — {e(rfq.rfq_id)}</title>
<meta name="description" content="Folio auditable de evaluación de cotizaciones industriales con trazabilidad por línea, norma ISO 8528-1 y control humano (HITL).">
<link rel="icon" type="image/svg+xml" href="{_FAVICON_DATA_URI}">
<style>
 @font-face{{
  font-family:'Manrope';
  font-style:normal;
  font-weight:400 800;
  font-display:swap;
  src:url('./fonts/manrope-latin-ext.woff2') format('woff2');
  unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C4,U+2113,U+2C60-2C7F,U+A720-A7FF;
 }}
 @font-face{{
  font-family:'Manrope';
  font-style:normal;
  font-weight:400 800;
  font-display:swap;
  src:url('./fonts/manrope-latin.woff2') format('woff2');
  unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD;
 }}
 @font-face{{
  font-family:'Fira Code';
  font-style:normal;
  font-weight:400 700;
  font-display:swap;
  src:url('./fonts/fira-code-latin-ext.woff2') format('woff2');
  unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C4,U+2113,U+2C60-2C7F,U+A720-A7FF;
 }}
 @font-face{{
  font-family:'Fira Code';
  font-style:normal;
  font-weight:400 700;
  font-display:swap;
  src:url('./fonts/fira-code-latin.woff2') format('woff2');
  unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD;
 }}
 :root{{
  --masthead-h:72px;
  --vellum:#F4F3EC;
  --vellum-bright:#FAF9F4;
  --marginalia:#EAE8DC;
  --selection:#E3E0CF;
  --dup-wash:#ECEAE0;
  --masthead:#192823;
  --masthead-fg:#F4F3EC;
  --masthead-muted:#B8C9C1;
  --datum-rule:#16201C;
  --hairline:#C8C5B3;
  --hairline-soft:#DAD7C7;
  --ink:#16201C;
  --ink-2:#303E38;
  --muted:#495851;
  --terracotta:#9E3818;
  --terracotta-hover:#7E2A10;
  --cite-wash:#F4DFC8;
  --focus-wash:#EFCBA8;
  --ok:#0D5C48;
  --hold:#9E3818;
  --warn:#7C4A08;
  --err:#8F1D1D;
  --dup:#505C56;
  --sans:'Manrope', system-ui, -apple-system, 'Segoe UI', sans-serif;
  --mono:'Fira Code', ui-monospace, SFMono-Regular, Menlo, monospace;
  --ease-out:cubic-bezier(0.22, 1, 0.36, 1);
 }}
 *{{box-sizing:border-box}}
 html{{scroll-behavior:smooth;scrollbar-width:thin;scrollbar-color:#9A9784 var(--vellum)}}
 ::selection{{background:#E5C8B3;color:var(--ink)}}
 body{{
  margin:0;
  font-family:var(--sans);
  font-size:14px;
  line-height:1.5;
  color:var(--ink);
  background:var(--vellum);
  -webkit-font-smoothing:antialiased;
  caret-color:var(--terracotta);
 }}
 .sr-only{{
  position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;
  clip:rect(0,0,0,0);white-space:nowrap;border:0;
 }}
 .mono{{font-family:var(--mono);font-variant-numeric:tabular-nums}}
 .strong{{font-weight:700;color:var(--ink)}}
 .muted{{color:var(--muted)}}
 .nowrap{{white-space:nowrap}}
 .r{{text-align:right}}
 .c{{text-align:center}}
 .ico{{flex-shrink:0;display:inline-block;vertical-align:middle}}

 :focus-visible{{outline:2px solid var(--terracotta);outline-offset:2px}}

 /* Tone Ink Vocabulary (Zero Pill Backgrounds) */
 .tone-ok{{color:var(--ok)}}
 .tone-hold{{color:var(--hold)}}
 .tone-warn{{color:var(--warn)}}
 .tone-err{{color:var(--err)}}
 .tone-dup{{color:var(--dup)}}
 .tone-muted{{color:var(--muted)}}
 .tone-ink{{color:var(--ink)}}

 /* Committed Deep Slate-Olive Masthead */
 .masthead{{
  background:var(--masthead);
  color:var(--masthead-fg);
  border-bottom:2px solid #0F1916;
  position:sticky;
  top:0;
  z-index:30;
 }}
 .masthead-inner{{
  max-width:1480px;
  margin:0 auto;
  padding:11px 28px;
  display:flex;
  align-items:center;
  justify-content:space-between;
  gap:18px;
  flex-wrap:wrap;
 }}
 .brand-wrap{{display:flex;align-items:center;gap:12px;min-width:0}}
 .brand-mark{{color:#E28A6B;flex-shrink:0}}
 .brand-copy{{min-width:0}}
 .title-line{{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap}}
 h1{{
  margin:0;
  font-size:21px;
  font-weight:800;
  letter-spacing:-0.024em;
  line-height:1.18;
  color:var(--masthead-fg);
  text-wrap:balance;
 }}
 h2,h3{{text-wrap:balance}}
 .rfq-id{{
  font-family:var(--mono);
  font-size:12px;
  font-weight:500;
  color:var(--masthead-muted);
  white-space:nowrap;
 }}
 .meta-line{{
  margin-top:2px;
  font-size:12px;
  color:var(--masthead-muted);
  display:flex;
  flex-wrap:wrap;
  gap:4px 14px;
 }}
 .meta-line strong{{color:var(--masthead-fg);font-weight:600}}
 .top-controls{{display:flex;align-items:center;gap:16px;flex-wrap:wrap}}

 /* Flat Underline View Switcher inside Masthead */
 .view-tabs{{
  display:inline-flex;
  align-items:center;
  gap:4px;
 }}
 .view-tab{{
  appearance:none;
  border:none;
  border-bottom:2px solid transparent;
  background:transparent;
  color:var(--masthead-muted);
  font-family:var(--sans);
  font-size:12.5px;
  font-weight:600;
  padding:7px 10px;
  cursor:pointer;
  white-space:nowrap;
  transition:color .15s var(--ease-out),border-color .15s var(--ease-out);
 }}
 .view-tab:hover{{color:#FFFFFF}}
 .view-tab[aria-selected="true"]{{color:#FFFFFF;border-bottom-color:#E28A6B}}

 .hdr-actions{{display:flex;align-items:center;gap:8px}}
 .hdr-btn{{
  appearance:none;
  display:inline-flex;
  align-items:center;
  gap:6px;
  padding:7px 12px;
  border-radius:2px;
  border:1px solid rgba(184,201,193,.38);
  background:transparent;
  color:var(--masthead-fg);
  font-family:var(--sans);
  font-size:12.5px;
  font-weight:600;
  cursor:pointer;
  white-space:nowrap;
  transition:background .15s var(--ease-out),border-color .15s var(--ease-out);
 }}
 .hdr-btn:hover{{background:rgba(244,243,236,.1);border-color:var(--masthead-fg)}}

 /* Continuous Folio Sheet Frame (Zero Floating Cards) */
 .folio-sheet{{
  max-width:1480px;
  margin:0 auto;
  border-left:1px solid var(--hairline);
  border-right:1px solid var(--hairline);
  background:var(--vellum);
 }}
 .view-panel{{display:none}}
 .view-panel.active{{display:block}}

 /* Executive Decision Band (62/38 Two-Zone Sheet Header) */
 .exec-band{{
  display:grid;
  grid-template-columns:minmax(0,1.58fr) minmax(380px,1fr);
  border-bottom:1.5px solid var(--datum-rule);
 }}
 .verdict-zone{{
  padding:22px 28px;
  display:flex;
  flex-direction:column;
  justify-content:space-between;
  gap:12px;
 }}
 .verdict-head{{
  display:flex;
  align-items:baseline;
  justify-content:space-between;
  gap:14px;
  flex-wrap:wrap;
 }}
 .verdict-head h2{{
  margin:0;
  font-size:26px;
  font-weight:800;
  letter-spacing:-0.03em;
  line-height:1.14;
  color:var(--ink);
 }}
 .verdict-summary{{
  margin:0;
  font-size:14px;
  line-height:1.6;
  color:var(--ink-2);
  max-width:68ch;
 }}
 .verdict-actions{{
  display:flex;
  align-items:center;
  gap:18px;
  flex-wrap:wrap;
  padding-top:2px;
 }}

 /* Marginalia Figures Ledger (3 Horizontal Rows, Zero Stat Boxes) */
 .marginalia-stats{{
  background:var(--marginalia);
  border-left:1.5px solid var(--datum-rule);
  display:flex;
  flex-direction:column;
  justify-content:center;
 }}
 .stat-row{{
  display:flex;
  align-items:baseline;
  justify-content:space-between;
  gap:16px;
  padding:13px 24px;
  border-bottom:1px solid var(--hairline);
 }}
 .stat-row:last-child{{border-bottom:none}}
 .stat-meta{{display:flex;flex-direction:column;gap:1px;min-width:0}}
 .stat-lbl{{font-size:13px;font-weight:700;color:var(--ink)}}
 .stat-sub{{font-size:12px;color:var(--muted)}}
 .stat-fig{{
  font-family:var(--mono);
  font-size:18px;
  font-weight:700;
  font-variant-numeric:tabular-nums;
  white-space:nowrap;
  text-align:right;
 }}
 .stat-fig .stat-unit{{font-family:var(--sans);font-size:13px;font-weight:600;color:var(--muted)}}

 /* Unified Two-Sheet Split Workspace (Zero Gap, Central 1.5px Datum Spine) */
 .split-folio{{
  display:grid;
  grid-template-columns:minmax(0,1.58fr) minmax(380px,1fr);
  align-items:stretch;
 }}
 .ledger-sheet{{
  min-width:0;
  display:flex;
  flex-direction:column;
 }}

 /* Ledger Toolbar & Underline Filter Tabs (Zero Pill Chips) */
 .ledger-bar{{
  padding:14px 28px 0;
  border-bottom:1px solid var(--datum-rule);
  display:flex;
  align-items:flex-end;
  justify-content:space-between;
  gap:14px;
  flex-wrap:wrap;
 }}
 .section-title{{
  margin:0 0 11px;
  font-size:16px;
  font-weight:800;
  letter-spacing:-0.015em;
  color:var(--ink);
 }}
 .filter-tabs{{
  display:flex;
  flex-wrap:wrap;
  gap:16px;
 }}
 .flt-btn{{
  appearance:none;
  border:none;
  border-bottom:2.5px solid transparent;
  background:none;
  color:var(--muted);
  padding:6px 2px 10px;
  margin-bottom:-1px;
  font-family:var(--sans);
  font-size:13px;
  font-weight:600;
  cursor:pointer;
  white-space:nowrap;
  transition:color .15s var(--ease-out),border-color .15s var(--ease-out);
 }}
 .flt-btn:hover{{color:var(--ink)}}
 .flt-btn[aria-pressed="true"]{{
  color:var(--ink);
  font-weight:800;
  border-bottom-color:var(--terracotta);
 }}

 /* Full-Bleed Survey Comparison Table */
 .table-wrap{{overflow-x:auto}}
 table.cmp-table{{width:100%;border-collapse:collapse;font-size:13px}}
 table.cmp-table caption{{
  text-align:left;
  font-size:12px;
  color:var(--muted);
  padding:8px 28px;
  background:var(--vellum-bright);
  border-bottom:1px solid var(--hairline-soft);
 }}
 table.cmp-table thead th{{
  padding:10px 12px;
  border-bottom:1px solid var(--datum-rule);
  font-size:12px;
  font-weight:700;
  color:var(--ink-2);
  text-align:left;
  white-space:nowrap;
  background:var(--vellum);
 }}
 table.cmp-table thead th:first-child{{padding-left:28px}}
 table.cmp-table thead th:last-child{{padding-right:20px}}
 table.cmp-table thead th.r{{text-align:right}}
 table.cmp-table thead th.c{{text-align:center}}
 .th-sub{{
  display:block;
  font-family:var(--mono);
  font-size:11px;
  font-weight:500;
  color:var(--muted);
  letter-spacing:.08em;
  margin-top:1px;
 }}
 .sort-btn{{
  appearance:none;
  background:none;
  border:none;
  padding:0;
  font:inherit;
  color:inherit;
  cursor:pointer;
  display:inline-flex;
  align-items:center;
  gap:4px;
 }}
 .sort-btn:hover{{color:var(--terracotta)}}
 .sort-btn[data-active="true"]{{color:var(--ink)}}
 .sort-ico path{{opacity:.35;transition:opacity .14s var(--ease-out)}}
 th[aria-sort="ascending"] .sort-ico .sort-up,
 th[aria-sort="descending"] .sort-ico .sort-dn{{opacity:1;color:var(--terracotta)}}

 table.cmp-table tbody td{{
  padding:13px 12px;
  border-bottom:1px solid var(--hairline);
  vertical-align:top;
 }}
 table.cmp-table tbody td:first-child{{padding-left:28px}}
 table.cmp-table tbody td:last-child{{padding-right:20px}}
 .cmp-row{{
  cursor:pointer;
  transition:background .15s var(--ease-out);
 }}
 .cmp-row:hover{{background:var(--vellum-bright)}}
 .cmp-row.selected{{
  background:var(--selection);
 }}
 .cmp-row.selected td{{
  border-bottom-color:#A8A48E;
 }}
 .cmp-row.is-dup{{
  background:var(--dup-wash);
  color:var(--dup);
 }}
 .cmp-row.is-dup .strong,.cmp-row.is-dup .offer-btn{{color:var(--dup)}}
 .cmp-row.is-dup.selected{{background:var(--selection);color:var(--ink)}}
 .cmp-row.is-dup.selected .offer-btn{{color:var(--terracotta)}}

 .offer-cell{{display:flex;align-items:flex-start;gap:8px}}
 .rank-num{{
  min-width:24px;
  font-size:12.5px;
  font-weight:700;
  color:var(--muted);
  padding-top:1px;
 }}
 .cmp-row.selected .rank-num{{color:var(--ink)}}
 .reticle-ico{{
  color:var(--terracotta);
  opacity:0;
  transform:translateX(-4px);
  margin-top:3px;
  transition:opacity .18s var(--ease-out),transform .18s var(--ease-out);
 }}
 .cmp-row.selected .reticle-ico{{opacity:1;transform:translateX(0)}}
 .offer-id{{min-width:0}}
 .offer-btn{{
  appearance:none;background:none;border:none;padding:0;margin:0;
  text-align:left;font-family:var(--sans);font-size:13.5px;font-weight:800;
  color:var(--ink);cursor:pointer;line-height:1.28;white-space:nowrap;
 }}
 .offer-btn:hover{{color:var(--terracotta);text-decoration:underline;text-underline-offset:3px}}
 .cmp-row.selected .offer-btn{{color:var(--terracotta)}}
 .cell-sub{{font-size:12px;color:var(--muted);margin-top:2px;line-height:1.35}}

 /* Unboxed Survey Status Marker */
 .st-mark{{
  display:inline-flex;
  align-items:center;
  gap:6px;
  font-size:12.5px;
  font-weight:700;
  line-height:1.3;
  white-space:nowrap;
 }}

 /* Calibrated Survey Scale Cell (Signature Move) */
 .scale-cell{{
  display:inline-flex;
  flex-direction:column;
  align-items:flex-end;
  gap:3px;
  min-width:116px;
 }}
 .datum-ruler{{display:block}}

 /* Unboxed 4-Mark Positional Verification Strip (D·C·M·P) */
 .rule-strip{{
  display:inline-grid;
  grid-template-columns:repeat(4,16px);
  gap:6px;
  align-items:center;
 }}
 .rule-mark{{
  display:inline-flex;
  align-items:center;
  justify-content:center;
  width:16px;
  height:16px;
 }}
 .empty-row td{{padding:24px 28px;text-align:center;color:var(--muted)}}

 /* Mobile Offer Folio Bands (Zero Floating Cards) */
 .mobile-bands{{display:none;flex-direction:column}}
 .mobile-legend{{
  padding:8px 16px;
  font-size:12px;
  color:var(--muted);
  background:var(--vellum-bright);
  border-bottom:1px solid var(--hairline-soft);
 }}
 .m-band{{
  padding:16px 18px;
  border-bottom:1.5px solid var(--datum-rule);
  display:flex;
  flex-direction:column;
  gap:12px;
  background:var(--vellum);
 }}
 .m-band.selected{{background:var(--selection)}}
 .m-band.is-dup{{background:var(--dup-wash)}}
 .m-band.is-dup .btn{{border-color:var(--hairline);color:var(--dup)}}
 .m-band-head{{display:flex;align-items:flex-start;justify-content:space-between;gap:10px;flex-wrap:wrap}}
 .m-band-id{{display:flex;align-items:flex-start;gap:8px}}
 .m-title{{font-weight:800;font-size:14.5px;color:var(--ink)}}
 .m-grid{{
  display:grid;
  grid-template-columns:repeat(2,minmax(0,1fr));
  gap:12px;
  padding-top:10px;
  border-top:1px solid var(--hairline);
 }}
 .m-grid>div{{display:flex;flex-direction:column;gap:2px}}
 .m-lbl{{font-size:12px;color:var(--muted);font-weight:600}}
 .m-band-foot{{
  display:flex;
  align-items:center;
  justify-content:space-between;
  gap:10px;
  padding-top:10px;
  border-top:1px solid var(--hairline);
 }}

 /* Flat Governance Queue Band (Inside Left Sheet) */
 .gov-band{{
  padding:20px 28px;
  border-top:1.5px solid var(--datum-rule);
 }}
 .gov-head{{
  display:flex;
  align-items:baseline;
  justify-content:space-between;
  gap:12px;
  flex-wrap:wrap;
  margin-bottom:8px;
 }}
 .gov-head h2{{margin:0;font-size:16px;font-weight:800;letter-spacing:-0.015em;color:var(--ink)}}
 .gov-meta{{font-size:12px;color:var(--muted)}}
 .gov-row{{
  display:grid;
  grid-template-columns:auto 1fr auto;
  align-items:baseline;
  gap:14px;
  padding:11px 0;
  border-top:1px solid var(--hairline);
 }}
 .gov-row.is-done .gov-main{{text-decoration:line-through;color:var(--muted)}}
 .gov-check{{display:inline-flex;align-items:center;gap:8px;cursor:pointer;white-space:nowrap}}
 .gov-cb{{width:16px;height:16px;accent-color:var(--terracotta);cursor:pointer}}
 .gov-code{{font-size:12px;font-weight:600;color:var(--ink)}}
 .gov-main{{min-width:0;font-size:13px;color:var(--ink-2);line-height:1.52;max-width:68ch}}
 .gov-owner{{color:var(--ink);font-weight:700}}

 /* Collapsible Normative Notes Band */
 .method-band{{
  padding:13px 28px;
  border-top:1px solid var(--hairline);
  background:var(--vellum-bright);
 }}
 .method-band summary{{
  cursor:pointer;
  font-size:13px;
  font-weight:700;
  color:var(--ink-2);
  display:flex;
  align-items:center;
  justify-content:space-between;
  gap:8px;
  list-style:none;
 }}
 .method-band summary::-webkit-details-marker{{display:none}}
 .chev-ico{{color:var(--muted);transition:transform .18s var(--ease-out)}}
 .method-band[open] .chev-ico{{transform:rotate(180deg)}}
 .method-list{{margin:10px 0 2px;padding-left:18px;display:grid;gap:6px;font-size:13px;color:var(--ink-2);max-width:68ch}}

 /* Right Flush Marginalia Evidence Inspector Folio */
 .inspector-folio{{
  background:var(--marginalia);
  border-left:1.5px solid var(--datum-rule);
  display:flex;
  flex-direction:column;
 }}
 .insp-sticky{{
  position:sticky;
  top:var(--masthead-h,72px);
  display:flex;
  flex-direction:column;
 }}
 .insp-head{{
  padding:18px 24px 14px;
  border-bottom:1px solid var(--hairline);
  display:flex;
  flex-direction:column;
  gap:6px;
 }}
 .insp-back{{
  display:none;
  appearance:none;
  background:none;
  border:none;
  padding:4px 0;
  font-family:var(--sans);
  font-size:13px;
  font-weight:700;
  color:var(--terracotta);
  cursor:pointer;
  align-self:flex-start;
 }}
 .insp-title-row{{display:flex;align-items:baseline;justify-content:space-between;gap:10px;flex-wrap:wrap}}
 .insp-title-row h2{{margin:0;font-size:17px;font-weight:800;letter-spacing:-0.018em;color:var(--ink)}}
 .insp-meta-row{{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;font-size:12px;color:var(--muted)}}
 .insp-tabs{{
  display:flex;
  gap:16px;
  padding:0 24px;
  border-bottom:1px solid var(--datum-rule);
 }}
 .insp-tab{{
  appearance:none;
  background:none;
  border:none;
  border-bottom:2.5px solid transparent;
  padding:11px 2px;
  margin-bottom:-1px;
  font-family:var(--sans);
  font-size:13px;
  font-weight:600;
  color:var(--muted);
  cursor:pointer;
  white-space:nowrap;
  transition:color .15s var(--ease-out),border-color .15s var(--ease-out);
 }}
 .insp-tab:hover{{color:var(--ink)}}
 .insp-tab[aria-selected="true"]{{
  color:var(--ink);
  font-weight:800;
  border-bottom-color:var(--terracotta);
 }}
 .insp-body{{padding:18px 24px 24px;display:flex;flex-direction:column;gap:16px}}
 .insp-subpanel{{display:none;flex-direction:column;gap:16px}}
 .insp-subpanel.active{{display:flex;animation:folioReveal .18s var(--ease-out)}}
 @keyframes folioReveal{{
  from{{opacity:.55;transform:translateY(3px)}}
  to{{opacity:1;transform:translateY(0)}}
 }}

 .insp-section-hd{{
  margin:6px 0 8px;
  font-size:13.5px;
  font-weight:800;
  letter-spacing:-0.01em;
  color:var(--ink);
 }}
 .rationale-copy{{
  margin:0;
  font-size:13.5px;
  line-height:1.58;
  color:var(--ink);
  max-width:64ch;
 }}
 .norm-note{{
  padding:10px 13px;
  background:var(--vellum-bright);
  border:1px solid var(--hairline);
  font-size:12.5px;
  line-height:1.52;
  color:var(--ink-2);
  max-width:64ch;
 }}

 /* Flat Rule Verification Rows (Zero Sub-Cards, Zero Pills) */
 .rule-list{{margin:0;padding:0;list-style:none;border-top:1px solid var(--hairline)}}
 .rule-item{{
  display:grid;
  grid-template-columns:18px 1fr;
  gap:10px;
  align-items:start;
  padding:9px 0;
  border-bottom:1px solid var(--hairline);
 }}
 .rule-item-head{{
  display:flex;
  align-items:baseline;
  justify-content:space-between;
  gap:8px;
  flex-wrap:wrap;
  font-size:12.5px;
 }}
 .rule-name{{display:flex;align-items:baseline;gap:7px;flex-wrap:wrap}}
 .rule-code{{font-family:var(--mono);font-size:11.5px;font-weight:600;color:var(--muted)}}
 .rule-verdict{{font-size:12px;font-weight:700;white-space:nowrap}}
 .rule-detail{{margin-top:2px;font-size:12.5px;line-height:1.48;color:var(--ink-2);max-width:60ch}}

 /* Specification Citation Index (Underlined Coordinates, Zero Pill Chips) */
 .cite-list{{margin:0;padding:0;list-style:none;border-top:1px solid var(--hairline)}}
 .cite-item{{
  padding:8px 0;
  border-bottom:1px solid var(--hairline);
  display:grid;
  grid-template-columns:118px 1fr;
  gap:8px;
  align-items:baseline;
  font-size:12.5px;
 }}
 .cite-field{{font-weight:700;color:var(--ink)}}
 .cite-val{{display:flex;flex-direction:column;gap:2px;min-width:0}}
 .cite-btn{{
  appearance:none;
  border:none;
  background:none;
  padding:0;
  align-self:flex-start;
  font-family:var(--mono);
  font-size:12px;
  font-weight:600;
  color:var(--terracotta);
  cursor:pointer;
  display:inline-flex;
  align-items:center;
  gap:4px;
  text-decoration:underline;
  text-underline-offset:3px;
 }}
 .cite-btn:hover{{color:var(--terracotta-hover)}}
 .cite-excerpt{{color:var(--ink-2);font-size:12px;overflow-wrap:anywhere}}

 /* Verbatim Paper Source Sheet */
 .src-box{{
  border:1px solid var(--hairline);
  background:var(--vellum-bright);
  font-family:var(--mono);
  font-size:12.5px;
 }}
 .src-line{{
  display:grid;
  grid-template-columns:46px 1fr;
  padding:4px 12px;
  border-bottom:1px solid var(--hairline-soft);
 }}
 .src-line:last-child{{border-bottom:none}}
 .src-line.cited{{background:var(--cite-wash)}}
 .src-line.focused{{background:var(--focus-wash)}}
 .ln{{
  color:var(--muted);
  user-select:none;
  display:inline-flex;
  align-items:center;
  justify-content:flex-end;
  gap:5px;
  padding-right:12px;
  font-variant-numeric:tabular-nums;
 }}
 .src-line.cited .ln,.src-line.focused .ln{{color:var(--ink);font-weight:700}}
 .ln-dot{{width:5px;height:5px;border-radius:50%;background:var(--terracotta);display:inline-block;flex-shrink:0}}
 .lc{{white-space:pre-wrap;overflow-wrap:anywhere;color:var(--ink)}}

 /* HITL Isolated Draft Form */
 .hitl-notice{{
  padding:10px 13px;
  background:var(--vellum-bright);
  border:1px solid var(--hairline);
  color:var(--ink-2);
  font-size:12.5px;
  line-height:1.5;
 }}
 .draft-fields{{display:grid;grid-template-columns:1fr 1fr;gap:10px}}
 .draft-fields .full{{grid-column:1 / -1}}
 .field-lbl{{display:block;font-size:12px;font-weight:700;color:var(--ink);margin-bottom:4px}}
 .field-input{{
  width:100%;
  padding:8px 10px;
  border:1px solid #B5B19C;
  border-radius:2px;
  font-family:var(--sans);
  font-size:13px;
  color:var(--ink);
  background:var(--vellum-bright);
 }}
 .field-input:focus{{border-color:var(--terracotta)}}
 .draft-guard{{
  padding:9px 12px;
  font-size:12px;
  background:var(--cite-wash);
  border:1px solid #D9A784;
  color:#7A270D;
 }}
 .mail-subj{{
  font-size:13px;
  font-weight:700;
  color:var(--ink);
  padding:8px 10px;
  background:var(--vellum-bright);
  border:1px solid var(--hairline);
 }}
 .mail-body{{
  margin:0;
  padding:12px 14px;
  border:1px solid var(--hairline);
  background:var(--vellum-bright);
  font-family:var(--sans);
  font-size:13px;
  line-height:1.58;
  white-space:pre-wrap;
  color:var(--ink);
  max-width:66ch;
 }}

 /* Buttons & Text Triggers */
 .btn-row{{display:flex;gap:10px;flex-wrap:wrap;align-items:center}}
 .btn{{
  appearance:none;
  border:1px solid var(--datum-rule);
  border-radius:2px;
  background:var(--vellum-bright);
  color:var(--ink);
  padding:8px 14px;
  font-family:var(--sans);
  font-size:12.5px;
  font-weight:700;
  display:inline-flex;
  align-items:center;
  gap:6px;
  cursor:pointer;
  transition:background .15s var(--ease-out),border-color .15s var(--ease-out),color .15s var(--ease-out);
 }}
 .btn:hover{{background:var(--selection)}}
 .btn.primary{{
  background:var(--terracotta);
  border-color:var(--terracotta);
  color:#FAF9F5;
 }}
 .btn.primary:hover{{background:var(--terracotta-hover);border-color:var(--terracotta-hover)}}

 .text-action{{
  appearance:none;
  background:none;
  border:none;
  padding:4px 0;
  font-family:var(--sans);
  font-size:12.5px;
  font-weight:700;
  color:var(--terracotta);
  cursor:pointer;
  white-space:nowrap;
  display:inline-flex;
  align-items:center;
  gap:5px;
  text-decoration:underline;
  text-underline-offset:3px;
 }}
 .text-action:hover{{color:var(--terracotta-hover)}}

 /* Full Sources & Audit JSON Views (Tiled Edge-to-Edge) */
 .subview-bar{{
  padding:18px 28px;
  border-bottom:1.5px solid var(--datum-rule);
  display:flex;
  align-items:center;
  justify-content:space-between;
  gap:14px;
  flex-wrap:wrap;
 }}
 .subview-bar h2{{margin:0;font-size:19px;font-weight:800;letter-spacing:-0.02em}}
 .search-input{{
  padding:8px 12px;
  border:1px solid #B5B19C;
  border-radius:2px;
  font-family:var(--sans);
  font-size:13px;
  min-width:250px;
  background:var(--vellum-bright);
  color:var(--ink);
 }}
 .src-grid{{
  display:grid;
  grid-template-columns:repeat(2,minmax(0,1fr));
 }}
 .src-sheet{{
  display:flex;
  flex-direction:column;
  border-bottom:1px solid var(--hairline);
  border-right:1px solid var(--hairline);
  background:var(--vellum-bright);
 }}
 .src-sheet:nth-child(2n){{border-right:none}}
 .src-head{{
  padding:12px 20px;
  background:var(--marginalia);
  border-bottom:1px solid var(--hairline);
  display:flex;
  align-items:center;
  justify-content:space-between;
  gap:10px;
  flex-wrap:wrap;
 }}
 .src-head-main{{display:flex;align-items:center;gap:12px;flex-wrap:wrap}}
 .src-head-actions{{display:flex;align-items:center;gap:14px;flex-wrap:wrap}}
 .file-title{{margin:0;font-family:var(--mono);font-size:13px;font-weight:700;color:var(--ink)}}
 .src-body{{padding:6px 0;flex:1;font-family:var(--mono);font-size:12.5px}}

 .json-wrap{{background:var(--vellum)}}
 .json-pre{{
  margin:0;
  padding:20px 28px;
  background:#151E1B;
  color:#E7ECE9;
  color-scheme:dark;
  scrollbar-width:thin;
  scrollbar-color:#4A5D55 #151E1B;
  font-family:var(--mono);
  font-size:12.5px;
  line-height:1.58;
  max-height:660px;
  overflow:auto;
 }}
 .warn-band{{
  padding:16px 28px;
  border-top:1.5px solid var(--warn);
  background:var(--cite-wash);
  color:var(--warn);
 }}
 .warn-band h3{{margin:0 0 6px;font-size:14px}}
 .empty-folio{{padding:28px;color:var(--muted)}}

 /* Footer */
 footer{{
  max-width:1480px;
  margin:0 auto;
  padding:16px 28px 34px;
  border-top:1.5px solid var(--datum-rule);
  display:flex;
  align-items:center;
  justify-content:space-between;
  gap:12px;
  flex-wrap:wrap;
  font-size:12px;
  color:var(--muted);
 }}
 footer a{{color:var(--ink-2);text-decoration:underline;text-underline-offset:3px;font-weight:700}}
 footer a:hover{{color:var(--terracotta)}}

 .print-only{{display:none}}

 /* Responsive Reflow */
 @media (max-width:1140px){{
  .exec-band{{grid-template-columns:1fr}}
  .marginalia-stats{{border-left:none;border-top:1px solid var(--datum-rule)}}
  .split-folio{{grid-template-columns:1fr}}
  .inspector-folio{{
   position:fixed;
   inset:0;
   z-index:50;
   border-left:none;
   overflow-y:auto;
   display:none;
  }}
  .inspector-folio.drawer-open{{display:flex}}
  .insp-sticky{{position:static}}
  .insp-back{{display:inline-flex;align-items:center;gap:6px}}
 }}
 @media (max-width:768px){{
  .masthead{{position:static}}
  .masthead-inner{{padding:12px 16px;gap:10px}}
  .folio-sheet{{border-left:none;border-right:none}}
  h1{{font-size:18px}}
  .top-controls{{width:100%;gap:8px}}
  .view-tabs{{width:100%;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));border-bottom:1px solid rgba(184,201,193,.25)}}
  .view-tab{{text-align:center;padding:8px 4px;font-size:12px}}
  .hdr-actions{{width:100%;display:grid;grid-template-columns:1fr 1fr;gap:8px}}
  .hdr-btn{{justify-content:center;padding:8px;font-size:12px}}
  .verdict-zone{{padding:16px}}
  .verdict-head h2{{font-size:20px}}
  .stat-row{{padding:11px 16px}}
  .stat-fig{{font-size:16px}}
  .ledger-bar{{padding:14px 16px 0;gap:6px}}
  .filter-tabs{{width:100%;gap:10px;flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none}}
  .filter-tabs::-webkit-scrollbar{{display:none}}
  .flt-btn{{font-size:12px}}
  .table-wrap{{display:none}}
  .mobile-bands{{display:flex}}
  .gov-band{{padding:16px}}
  .gov-row{{grid-template-columns:1fr;gap:6px}}
  .gov-cta{{justify-self:start}}
  .method-band{{padding:13px 16px}}
  .insp-head,.insp-body{{padding-left:16px;padding-right:16px}}
  .insp-tabs{{padding:0 16px}}
  .cite-item{{grid-template-columns:1fr;gap:2px}}
  .src-grid{{grid-template-columns:1fr}}
  .src-sheet{{border-right:none}}
  .draft-fields{{grid-template-columns:1fr}}
  .subview-bar{{padding:16px}}
  .json-pre{{padding:16px;white-space:pre-wrap;overflow-wrap:anywhere}}
  footer{{padding:16px 16px 28px}}
 }}
 @media (pointer:coarse){{
  .hdr-btn,.flt-btn,.btn,.cite-btn,.text-action,.insp-tab,.view-tab{{min-height:44px;display:inline-flex;align-items:center}}
 }}
 @media (prefers-reduced-motion:reduce){{
  html{{scroll-behavior:auto}}
  *{{transition:none !important;animation:none !important}}
 }}
 @media print{{
  body,.folio-sheet,.marginalia-stats,.method-band{{background:#FFFFFF;color:#000000;font-size:10.5pt}}
  .masthead{{position:static;background:#FFFFFF;color:#000000;border-bottom:2px solid #000000}}
  h1,.rfq-id,.meta-line,.meta-line strong{{color:#000000 !important}}
  .view-tabs,.hdr-actions,.filter-tabs,.gov-cta,.inspector-folio,.mobile-bands,.btn-row,.verdict-actions,.search-input{{display:none !important}}
  .table-wrap{{display:block !important;overflow:visible}}
  .exec-band,.split-folio{{display:block}}
  .marginalia-stats{{border-top:1px solid #000000;border-left:none}}
  .print-only{{display:block;padding:18px 28px}}
  .print-offer{{border-top:1px solid #888888;padding:10px 0;break-inside:avoid}}
  .print-offer h3{{margin:0 0 4px;font-size:11.5pt}}
  .print-offer ul{{margin:6px 0;padding-left:18px}}
 }}
</style>
</head>
<body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true">
 <defs>
  <pattern id="hatch-hold" width="5" height="5" patternTransform="rotate(45 0 0)" patternUnits="userSpaceOnUse">
   <line x1="0" y1="0" x2="0" y2="5" stroke="#9E3818" stroke-width="1.35"/>
  </pattern>
 </defs>
</svg>
<div id="live-status" class="sr-only" role="status" aria-live="polite"></div>

<header class="masthead">
 <div class="masthead-inner">
  <div class="brand-wrap">
   <svg class="brand-mark" width="24" height="24" viewBox="0 0 24 24" fill="none" aria-hidden="true">
    <circle cx="12" cy="12" r="8" stroke="currentColor" stroke-width="1.7"/>
    <path d="M12 2V7M12 17V22M2 12H7M17 12H22" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>
    <circle cx="12" cy="12" r="2.2" fill="currentColor"/>
   </svg>
   <div class="brand-copy">
    <div class="title-line">
     <h1>{e(rfq.title)}</h1>
     <span class="rfq-id">{e(rfq.rfq_id)}</span>
    </div>
    <div class="meta-line">
     <span>Umbral <strong class="mono">≥ {e(es_num(rfq.required_power_value))} {e(rfq.required_power_unit)} {e(rfq.required_power_regime)}</strong></span>
     <span>Cambio <strong class="mono">{e(fx_label)}</strong></span>
     <span class="nowrap">{e(formatted_utc)}</span>
    </div>
   </div>
  </div>

  <div class="top-controls">
   <nav class="view-tabs" role="tablist" aria-label="Vistas del folio">
    <button type="button" class="view-tab" role="tab" id="vtab-mesa" aria-selected="true" aria-controls="view-mesa" tabindex="0" data-view="mesa">Evaluación</button>
    {sources_view_btn}
    <button type="button" class="view-tab" role="tab" id="vtab-json" aria-selected="false" aria-controls="view-json" tabindex="-1" data-view="json">Audit JSON</button>
   </nav>
   <div class="hdr-actions">
    <button type="button" class="hdr-btn" id="btn-export-csv">
     <svg class="ico" width="14" height="14" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M8 2.5V10.5M8 10.5L5 7.5M8 10.5L11 7.5M2.5 13H13.5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>
     <span>Exportar CSV</span>
    </button>
    <button type="button" class="hdr-btn" id="btn-print">
     <svg class="ico" width="14" height="14" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M4.5 5.5V2.5H11.5V5.5M4.5 11H3V6.5H13V11H11.5M4.5 9.5H11.5V13.5H4.5V9.5Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>
     <span>Imprimir acta</span>
    </button>
   </div>
  </div>
 </div>
</header>

<main class="folio-sheet">
 <section id="view-mesa" class="view-panel active" role="tabpanel" aria-labelledby="vtab-mesa">
  <section class="exec-band" aria-label="Dictamen ejecutivo y magnitudes de licitación">
   <div class="verdict-zone">
    <div class="verdict-head">
     <h2>{e(verdict_title)}</h2>
     <span class="st-mark tone-{verdict_tone}">{_svg_survey_symbol(verdict_sym)}<span>{e(verdict_tag)}</span></span>
    </div>
    <p class="verdict-summary">{summary_html}</p>
    <div class="verdict-actions">
     {exec_primary_cta}
     {exec_secondary_cta}
    </div>
   </div>

   <div class="marginalia-stats" aria-label="Magnitudes clave de la evaluación">
    <div class="stat-row">
     <div class="stat-meta">
      <span class="stat-lbl">{e(kpi1_label)}</span>
      <span class="stat-sub">{e(kpi1_sub)}</span>
     </div>
     <div class="stat-fig tone-{kpi1_tone}">{e(kpi1_val)}</div>
    </div>
    <div class="stat-row">
     <div class="stat-meta">
      <span class="stat-lbl">Cobertura documental</span>
      <span class="stat-sub">{e(kpi2_sub)}</span>
     </div>
     <div class="stat-fig">{result.unique_quotes_evaluated} <span class="stat-unit">de {result.total_quotes_received}</span></div>
    </div>
    <div class="stat-row">
     <div class="stat-meta">
      <span class="stat-lbl">Gobernanza humana (HITL)</span>
      <span class="stat-sub">{e(kpi3_sub)}</span>
     </div>
     <div class="stat-fig tone-warn" id="kpi-pending-count"><span>{pending_count}</span> <span class="stat-unit">{'pendiente' if pending_count == 1 else 'pendientes'}</span></div>
    </div>
   </div>
  </section>

  <div class="split-folio">
   <div class="ledger-sheet">
    <section aria-label="Cuadro comparativo de cotizaciones">
     <div class="ledger-bar">
      <h2 class="section-title">Cuadro comparativo</h2>
      <div class="filter-tabs" role="group" aria-label="Filtrar ofertas por dictamen">
       <button type="button" class="flt-btn" data-filter="ALL" aria-pressed="true">Todas ({bucket_counts['ALL']})</button>
       <button type="button" class="flt-btn" data-filter="ELIGIBLE" aria-pressed="false">Elegibles ({bucket_counts['ELIGIBLE']})</button>
       <button type="button" class="flt-btn" data-filter="ACTION" aria-pressed="false">Por aclarar ({bucket_counts['ACTION']})</button>
       <button type="button" class="flt-btn" data-filter="EXCLUDED" aria-pressed="false">Excluidas ({bucket_counts['EXCLUDED']})</button>
      </div>
     </div>

     <div class="table-wrap">
      <table class="cmp-table" id="cmp-table">
       <caption>Ordenado por prioridad de decisión. La línea vertical de cada escala marca la referencia #1 (* diferencial sujeto a aclaración técnica en {e(rfq.required_power_unit)} {e(rfq.required_power_regime)}); selecciona una fila para auditar su respaldo a la derecha.</caption>
       <thead>
        <tr>
         <th scope="col" aria-sort="ascending"><button type="button" class="sort-btn" data-sort="priority" data-active="true"><span>Oferta</span>{_ICO_SORT}</button></th>
         <th scope="col">Dictamen</th>
         <th scope="col">Potencia</th>
         <th scope="col" class="r" aria-sort="none"><button type="button" class="sort-btn" data-sort="price"><span>Precio USD</span>{_ICO_SORT}</button></th>
         <th scope="col" class="r" aria-sort="none"><button type="button" class="sort-btn" data-sort="delivery"><span>Escala vs #1 · Plazo</span>{_ICO_SORT}</button></th>
         <th scope="col" class="c" title="Duplicados · Completitud · Moneda · Potencia">Reglas<span class="th-sub">D·C·M·P</span></th>
        </tr>
       </thead>
       <tbody id="compare-tbody">
        {''.join(table_rows)}
        <tr id="empty-filter-row" class="empty-row" hidden>
         <td colspan="6">Ninguna oferta coincide con este filtro. <button type="button" class="text-action" id="reset-filter-btn">Mostrar todas las ofertas</button></td>
        </tr>
       </tbody>
      </table>
     </div>

     <div class="mobile-bands" id="mobile-cards">
      <div class="mobile-legend">Línea vertical en escala = referencia #1 · * Diferencial sujeto a aclaración en {e(rfq.required_power_unit)} {e(rfq.required_power_regime)}.</div>
      {''.join(mobile_bands)}
      <div id="mobile-empty" class="empty-folio" hidden>
       Ninguna oferta coincide con este filtro. <button type="button" class="text-action" id="mobile-reset-btn">Mostrar todas las ofertas</button>
      </div>
     </div>
    </section>

    <section class="gov-band" aria-label="Cola de aprobación humana">
     <div class="gov-head">
      <h2>Cola de aprobación humana</h2>
      <span class="gov-meta" id="gov-progress-label">{pending_count} {'pendiente' if pending_count == 1 else 'pendientes'} · envío automático deshabilitado</span>
     </div>
     <div id="gov-list">{gov_html}</div>
    </section>

    <details class="method-band">
     <summary><span>Criterios normativos y de cálculo aplicados a esta licitación</span>{_ICO_CHEVRON}</summary>
     <ul class="method-list">
      {''.join(f'<li>{m}</li>' for m in method_notes)}
     </ul>
    </details>

    {warnings_html}
   </div>

   <aside class="inspector-folio" id="evidence-inspector" aria-label="Folio de evidencia y borradores">
    <div class="insp-sticky">
     <div class="insp-head">
      <button type="button" class="insp-back" id="btn-close-drawer">{_ICO_ARROW_L}<span>Volver al cuadro comparativo</span></button>
      <div class="insp-title-row">
       <h2 id="insp-title">{e(insp_init_title)}</h2>
       <div id="insp-badge">{insp_init_badge}</div>
      </div>
      <div class="insp-meta-row">
       <span id="insp-meta" class="mono">{e(insp_init_meta)}</span>
       <button type="button" class="text-action" id="btn-copy-sha"><span>Copiar hash</span></button>
      </div>
     </div>

     <div class="insp-tabs" role="tablist" aria-label="Secciones del folio de evidencia">
      <button type="button" class="insp-tab" role="tab" id="itab-rules" aria-selected="true" aria-controls="ipanel-rules" tabindex="0" data-itab="rules">Reglas y citas</button>
      <button type="button" class="insp-tab" role="tab" id="itab-source" aria-selected="false" aria-controls="ipanel-source" tabindex="-1" data-itab="source">Documento fuente</button>
      <button type="button" class="insp-tab" role="tab" id="itab-draft" aria-selected="false" aria-controls="ipanel-draft" tabindex="-1" data-itab="draft">Borrador HITL</button>
     </div>

     <div class="insp-body">
      <div id="ipanel-rules" class="insp-subpanel active" role="tabpanel" aria-labelledby="itab-rules"></div>
      <div id="ipanel-source" class="insp-subpanel" role="tabpanel" aria-labelledby="itab-source"></div>
      <div id="ipanel-draft" class="insp-subpanel" role="tabpanel" aria-labelledby="itab-draft"></div>
     </div>
    </div>
   </aside>
  </div>

  <section class="print-only" aria-label="Anexo de auditoría imprimible">
   <h2>Anexo de trazabilidad documental</h2>
   {''.join(print_audit_blocks)}
  </section>
 </section>

 {f'''<section id="view-fuentes" class="view-panel" role="tabpanel" aria-labelledby="vtab-fuentes">
  <div class="subview-bar">
   <h2>Documentos originales recibidos</h2>
   <input type="search" id="src-search" class="search-input" placeholder="Filtrar por texto, moneda o archivo…" aria-label="Buscar en documentos originales">
  </div>
  {source_docs_html}
 </section>''' if has_sources else ''}

 <section id="view-json" class="view-panel" role="tabpanel" aria-labelledby="vtab-json">
  <div class="json-wrap">
   <div class="subview-bar">
    <div>
     <h2>Registro inmutable (audit_log.json)</h2>
     <div class="cell-sub">Reglas v{e(result.rules_version)} · Extractor {e(result.extractor_mode)} (llamadas LLM: {result.llm_calls_made}, caché: {result.llm_cache_hits}, costo IA: USD {e(str(result.estimated_total_llm_cost_usd))})</div>
    </div>
    <div class="btn-row">
     <input type="search" id="json-search" class="search-input" placeholder="Filtrar líneas del JSON…" aria-label="Filtrar líneas del JSON">
     <button type="button" class="btn" id="btn-copy-json">Copiar JSON</button>
     <button type="button" class="btn primary" id="btn-download-json">Descargar JSON</button>
    </div>
   </div>
   <pre class="json-pre" id="audit-json-view">{e(audit_json_raw)}</pre>
  </div>
 </section>
</main>

<footer>
 <div>Quote Evaluator · Reglas v{e(result.rules_version)} · Aritmética Decimal · Control humano obligatorio (sin envío SMTP)</div>
 <div>{footer_right}</div>
</footer>

<script id="audit-data" type="application/json">{audit_json_safe}</script>
<script id="sources-data" type="application/json">{sources_json_safe}</script>
<script id="ui-meta" type="application/json">{ui_meta_safe}</script>
<script>
const AUDIT = JSON.parse(document.getElementById('audit-data').textContent);
const SOURCES = JSON.parse(document.getElementById('sources-data').textContent);
const UI = JSON.parse(document.getElementById('ui-meta').textContent);
const DEC_MAP = Object.fromEntries(UI.decisions.map(d => [d.quote_label, d]));
const STORAGE_PREFIX = 'qe:' + UI.rfq_id + ':';

const STATE = {{
  view: 'mesa',
  offer: UI.default_offer,
  itab: 'rules',
  filter: 'ALL',
  focusLine: null,
  sortKey: 'priority',
  sortDir: 1,
  prevItab: null
}};

function announce(msg) {{
  const el = document.getElementById('live-status');
  if (!el) return;
  el.textContent = '';
  requestAnimationFrame(() => {{ el.textContent = msg; }});
}}

function esc(str) {{
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}}

function svgSurvey(kind) {{
  if (kind === 'benchmark') return '<svg class="ico" width="15" height="15" viewBox="0 0 16 16" fill="none" aria-hidden="true"><circle cx="8" cy="8" r="5.5" stroke="currentColor" stroke-width="1.6"/><circle cx="8" cy="8" r="2.3" fill="currentColor"/></svg>';
  if (kind === 'station') return '<svg class="ico" width="15" height="15" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M8 2.3L13.8 12.7H2.2L8 2.3Z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><circle cx="8" cy="9.2" r="1.3" fill="currentColor"/></svg>';
  if (kind === 'partial') return '<svg class="ico" width="15" height="15" viewBox="0 0 16 16" fill="none" aria-hidden="true"><circle cx="8" cy="8" r="5.5" stroke="currentColor" stroke-width="1.6"/><path d="M8 2.5A5.5 5.5 0 0 1 8 13.5Z" fill="currentColor"/></svg>';
  if (kind === 'cross') return '<svg class="ico" width="15" height="15" viewBox="0 0 16 16" fill="none" aria-hidden="true"><circle cx="8" cy="8" r="5.5" stroke="currentColor" stroke-width="1.6"/><path d="M5.5 5.5L10.5 10.5M10.5 5.5L5.5 10.5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>';
  return '<svg class="ico" width="15" height="15" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M2.5 6.2H13.5M2.5 9.8H13.5" stroke="currentColor" stroke-width="1.5" stroke-dasharray="2.4 2.2" stroke-linecap="round"/></svg>';
}}

function svgMark(kind) {{
  if (kind === 'check') return '<svg width="13" height="13" viewBox="0 0 14 14" fill="none" aria-hidden="true"><path d="M2.6 7.3L5.4 10.1L11.4 3.9" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  if (kind === 'alert') return '<svg width="13" height="13" viewBox="0 0 14 14" fill="none" aria-hidden="true"><path d="M7 2.6V7.6" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><circle cx="7" cy="10.6" r="1.15" fill="currentColor"/></svg>';
  if (kind === 'pause') return '<svg width="13" height="13" viewBox="0 0 14 14" fill="none" aria-hidden="true"><path d="M4.8 3.2V10.8M9.2 3.2V10.8" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>';
  return '<svg width="13" height="13" viewBox="0 0 14 14" fill="none" aria-hidden="true"><path d="M3.6 3.6L10.4 10.4M10.4 3.6L3.6 10.4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>';
}}

function svgIcon(kind) {{
  if (kind === 'check') return '<svg class="ico" width="13" height="13" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M3.5 8.3L6.6 11.4L12.8 4.8" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  if (kind === 'arrow-r') return '<svg class="ico" width="13" height="13" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M3.2 8H12.8M9.2 4.4L12.8 8L9.2 11.6" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  if (kind === 'arrow-l') return '<svg class="ico" width="13" height="13" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M12.8 8H3.2M6.8 4.4L3.2 8L6.8 11.6" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  return '<svg class="ico" width="12" height="12" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M4.8 11.2L11.2 4.8M6.2 4.8H11.2V9.8" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"/></svg>';
}}

function flashButtonLabel(btn, tempText, withCheck = false) {{
  if (!btn) return;
  if (!btn.dataset.origHtml) btn.dataset.origHtml = btn.innerHTML;
  clearTimeout(btn._lblTimer);
  btn.innerHTML = (withCheck ? svgIcon('check') : '') + '<span>' + esc(tempText) + '</span>';
  btn._lblTimer = setTimeout(() => {{
    btn.innerHTML = btn.dataset.origHtml;
  }}, 1600);
}}

function copyTextSafe(text, btn, okMsg) {{
  const onOk = () => {{
    flashButtonLabel(btn, 'Copiado', true);
    announce(okMsg || 'Texto copiado al portapapeles.');
  }};
  const onFail = () => {{
    flashButtonLabel(btn, 'No se pudo copiar', false);
    announce('No se pudo acceder al portapapeles; selecciona el texto manualmente.');
  }};
  if (navigator.clipboard && window.isSecureContext) {{
    navigator.clipboard.writeText(text).then(onOk).catch(() => fallbackCopy(text, onOk, onFail));
  }} else {{
    fallbackCopy(text, onOk, onFail);
  }}
}}

function fallbackCopy(text, onOk, onFail) {{
  try {{
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.focus();
    ta.select();
    const ok = document.execCommand('copy');
    document.body.removeChild(ta);
    if (ok) onOk(); else onFail();
  }} catch (_) {{
    onFail();
  }}
}}

function downloadBlob(content, mime, filename, btn, label) {{
  const url = URL.createObjectURL(new Blob([content], {{ type: mime }}));
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  flashButtonLabel(btn, 'Descargado', true);
  announce(label || ('Archivo ' + filename + ' descargado.'));
}}

function safeCsvCell(v) {{
  const s = String(v ?? '');
  const guarded = s && ['=', '+', '-', '@'].includes(s[0]) ? "'" + s : s;
  return '"' + guarded.replace(/"/g, '""') + '"';
}}

function exportCsv(btn) {{
  const headers = [
    'rank','oferta','proveedor','estado','potencia_reportada','potencia_comparable_kw_cop',
    'precio_original','tasa_aplicada','precio_usd','usd_por_kw_cop','entrega_dias',
    'garantia_meses','faltantes','duplicado_de','archivo','sha256'
  ];
  const lines = [headers.map(safeCsvCell).join(',')];
  for (const d of AUDIT.decisions) {{
    const miss = (d.missing || []).map(m => m.field + ':' + m.kind).join(';');
    lines.push([
      d.rank ?? '', d.quote_label, d.supplier_name, d.status, d.reported_power_display ?? '',
      d.comparable_power_kw_cop ?? '', d.original_price_display ?? '', d.exchange_rate_applied ?? '',
      d.normalized_price_usd ?? '', d.usd_per_kw_cop ?? '', d.delivery_days ?? '',
      d.warranty_months ?? '', miss, d.duplicate_of ?? '', d.source_file, d.document_sha256
    ].map(safeCsvCell).join(','));
  }}
  downloadBlob('\\ufeff' + lines.join('\\r\\n'), 'text/csv;charset=utf-8', 'comparativo_' + UI.rfq_id + '.csv', btn, 'Cuadro comparativo CSV descargado.');
}}

function bindTablist(selector, onActivate) {{
  const tabs = Array.from(document.querySelectorAll(selector));
  tabs.forEach((tab, i) => {{
    tab.addEventListener('click', () => onActivate(tab));
    tab.addEventListener('keydown', (ev) => {{
      let next = null;
      if (ev.key === 'ArrowRight') next = tabs[(i + 1) % tabs.length];
      else if (ev.key === 'ArrowLeft') next = tabs[(i - 1 + tabs.length) % tabs.length];
      else if (ev.key === 'Home') next = tabs[0];
      else if (ev.key === 'End') next = tabs[tabs.length - 1];
      if (next) {{
        ev.preventDefault();
        next.focus();
        onActivate(next);
      }}
    }});
  }});
}}

function setView(viewName, syncHash = true) {{
  if (viewName === 'fuentes' && !UI.has_sources) viewName = 'mesa';
  STATE.view = viewName;
  document.querySelectorAll('.view-tab').forEach(btn => {{
    const active = btn.dataset.view === viewName;
    btn.setAttribute('aria-selected', active ? 'true' : 'false');
    btn.tabIndex = active ? 0 : -1;
  }});
  document.querySelectorAll('.view-panel').forEach(p => {{
    p.classList.toggle('active', p.id === 'view-' + viewName);
  }});
  if (syncHash) pushHash();
}}

function setInspectorTab(itabName, syncHash = true) {{
  STATE.itab = itabName;
  document.querySelectorAll('.insp-tab').forEach(btn => {{
    const active = btn.dataset.itab === itabName;
    btn.setAttribute('aria-selected', active ? 'true' : 'false');
    btn.tabIndex = active ? 0 : -1;
  }});
  document.querySelectorAll('.insp-subpanel').forEach(p => {{
    p.classList.toggle('active', p.id === 'ipanel-' + itabName);
  }});
  if (syncHash) pushHash();
}}

function openDrawerIfCompact(triggerEl) {{
  const insp = document.getElementById('evidence-inspector');
  if (window.matchMedia('(max-width: 1140px)').matches) {{
    STATE.drawerTrigger = triggerEl || document.activeElement;
    insp.classList.add('drawer-open');
    document.body.style.overflow = 'hidden';
    const back = document.getElementById('btn-close-drawer');
    if (back) back.focus();
  }}
}}

function closeDrawer() {{
  const insp = document.getElementById('evidence-inspector');
  const wasOpen = insp.classList.contains('drawer-open');
  insp.classList.remove('drawer-open');
  document.body.style.overflow = '';
  if (wasOpen && STATE.drawerTrigger && typeof STATE.drawerTrigger.focus === 'function') {{
    STATE.drawerTrigger.focus();
    STATE.drawerTrigger = null;
  }}
}}

function getDraftMeta(label) {{
  const key = STORAGE_PREFIX + 'draft:' + label;
  const sharedKey = STORAGE_PREFIX + 'signer';
  let local = {{ to: '' }};
  let signer = {{ name: '', role: '' }};
  try {{
    local = Object.assign(local, JSON.parse(sessionStorage.getItem(key) || '{{}}'));
    signer = Object.assign(signer, JSON.parse(sessionStorage.getItem(sharedKey) || '{{}}'));
  }} catch (_) {{}}
  return {{ to: local.to, name: signer.name, role: signer.role }};
}}

function saveDraftMeta(label, patch) {{
  try {{
    if ('to' in patch) {{
      sessionStorage.setItem(STORAGE_PREFIX + 'draft:' + label, JSON.stringify({{ to: patch.to }}));
    }}
    if ('name' in patch || 'role' in patch) {{
      const cur = getDraftMeta(label);
      sessionStorage.setItem(STORAGE_PREFIX + 'signer', JSON.stringify({{
        name: 'name' in patch ? patch.name : cur.name,
        role: 'role' in patch ? patch.role : cur.role
      }}));
    }}
  }} catch (_) {{}}
}}

function interpolateDraftBody(rawBody, meta) {{
  let body = rawBody;
  if (meta.name && meta.name.trim()) {{
    body = body.replace('[Nombre del responsable]', meta.name.trim());
  }}
  if (meta.role && meta.role.trim()) {{
    body = body.replace('[Cargo]', meta.role.trim());
  }}
  return body;
}}

function renderInspector() {{
  const d = DEC_MAP[STATE.offer];
  if (!d) return;

  document.getElementById('insp-title').textContent = 'Oferta ' + d.quote_label + ' · ' + d.supplier_name;
  document.getElementById('insp-badge').innerHTML =
    '<span class="st-mark tone-' + esc(d.tone) + '">' + svgSurvey(d.symbol) + '<span>' + esc(d.status_label) + '</span></span>';
  document.getElementById('insp-meta').textContent = d.source_file + ' · SHA-256 ' + d.sha256.slice(0, 16) + '…';

  const shaBtn = document.getElementById('btn-copy-sha');
  shaBtn.onclick = () => copyTextSafe(d.sha256, shaBtn, 'Hash SHA-256 completo copiado.');

  const rulesHtml = d.rules.map(r => (
    '<li class="rule-item">' +
    '<span class="rule-mark tone-' + esc(r.tone) + '">' + svgMark(r.mark) + '</span>' +
    '<div><div class="rule-item-head">' +
    '<span class="rule-name"><span class="rule-code">' + esc(r.rule_id) + '</span><strong>' + esc(r.title) + '</strong></span>' +
    '<span class="rule-verdict tone-' + esc(r.tone) + '">' + esc(r.outcome_label) + '</span></div>' +
    '<div class="rule-detail">' + esc(r.detail) + '</div></div></li>'
  )).join('');

  const citesHtml = d.citations.map(c => {{
    const loc = c.file_name + ':L' + c.line_number;
    const locEl = (UI.has_sources && c.line_number != null)
      ? '<button type="button" class="cite-btn" data-jump-line="' + c.line_number + '"><span>' + esc(loc) + '</span>' + svgIcon('arrow-ur') + '</button>'
      : '<code class="mono">' + esc(loc) + '</code>';
    return '<li class="cite-item"><span class="cite-field">' + esc(c.label) + '</span><span class="cite-val">' + locEl + '<span class="cite-excerpt">«' + esc(c.raw_excerpt) + '»</span></span></li>';
  }}).join('') || '<li class="muted">Sin citas registradas.</li>';

  document.getElementById('ipanel-rules').innerHTML =
    '<p class="rationale-copy">' + esc(d.rationale) + '</p>' +
    (d.context_note ? '<div class="norm-note">' + esc(d.context_note) + '</div>' : '') +
    '<div><h3 class="insp-section-hd">Verificación de reglas</h3><ul class="rule-list">' + rulesHtml + '</ul></div>' +
    '<div><h3 class="insp-section-hd">Citas literales en documento fuente</h3><ul class="cite-list">' + citesHtml + '</ul></div>' +
    '<div class="btn-row">' +
    (UI.has_sources && d.focus_line ? '<button type="button" class="btn primary" id="btn-open-src-focus"><span>Inspeccionar <span class="mono">' + esc(d.source_file) + ':L' + d.focus_line + '</span></span>' + svgIcon('arrow-r') + '</button>' : '') +
    (d.has_draft ? '<button type="button" class="btn" id="btn-open-draft-tab"><span>Preparar borrador HITL</span>' + svgIcon('arrow-r') + '</button>' : '') +
    '</div>';

  document.querySelectorAll('#ipanel-rules .cite-btn').forEach(b => {{
    b.addEventListener('click', () => {{
      STATE.prevItab = 'rules';
      STATE.focusLine = Number(b.dataset.jumpLine);
      renderSourcePane(d);
      setInspectorTab('source');
      announce('Mostrando línea ' + STATE.focusLine + ' de ' + d.source_file + '.');
    }});
  }});
  const openSrcBtn = document.getElementById('btn-open-src-focus');
  if (openSrcBtn) {{
    openSrcBtn.addEventListener('click', () => {{
      STATE.prevItab = 'rules';
      STATE.focusLine = d.focus_line;
      renderSourcePane(d);
      setInspectorTab('source');
    }});
  }}
  const openDrBtn = document.getElementById('btn-open-draft-tab');
  if (openDrBtn) {{
    openDrBtn.addEventListener('click', () => setInspectorTab('draft'));
  }}

  renderSourcePane(d);
  renderDraftPane(d);
}}

function renderSourcePane(d) {{
  const panel = document.getElementById('ipanel-source');
  const raw = SOURCES[d.source_file];
  if (!raw) {{
    panel.innerHTML = '<div class="norm-note">Texto fuente no adjunto para ' + esc(d.source_file) + '.</div>';
    return;
  }}
  const citedSet = new Set(d.citations.map(c => c.line_number).filter(n => n != null));
  const focusLine = STATE.focusLine ?? d.focus_line;
  const rows = raw.split(/\\r?\\n/).map((line, i) => {{
    const ln = i + 1;
    const isFocus = ln === focusLine;
    const isCited = citedSet.has(ln);
    const cls = isFocus ? 'src-line focused' : (isCited ? 'src-line cited' : 'src-line');
    const dot = (isFocus || isCited) ? '<span class="ln-dot" aria-hidden="true"></span>' : '';
    const aria = isFocus ? ' aria-label="Línea seleccionada ' + ln + '"' : (isCited ? ' aria-label="Línea citada ' + ln + '"' : '');
    const lnPad = String(ln).padStart(2, '0');
    return '<div class="' + cls + '" data-ln="' + ln + '"' + aria + '><span class="ln">' + dot + lnPad + '</span><span class="lc">' + esc(line || ' ') + '</span></div>';
  }}).join('');

  panel.innerHTML =
    '<div class="insp-meta-row">' +
    '<span>Líneas citadas marcadas con punto terracota; línea activa resaltada.</span>' +
    (STATE.prevItab ? '<button type="button" class="text-action" id="btn-back-rules">' + svgIcon('arrow-l') + '<span>Volver a reglas</span></button>' : '') +
    '</div>' +
    '<div class="src-box">' + rows + '</div>' +
    (UI.has_sources ? '<div class="btn-row"><button type="button" class="text-action" id="btn-all-sources"><span>Ver todos los archivos fuente</span>' + svgIcon('arrow-r') + '</button></div>' : '');

  const backBtn = document.getElementById('btn-back-rules');
  if (backBtn) backBtn.addEventListener('click', () => setInspectorTab('rules'));
  const allBtn = document.getElementById('btn-all-sources');
  if (allBtn) {{
    allBtn.addEventListener('click', () => {{
      closeDrawer();
      setView('fuentes');
      const target = document.getElementById('doc-' + d.source_file);
      if (target) target.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
    }});
  }}
}}

function renderDraftPane(d) {{
  const panel = document.getElementById('ipanel-draft');
  if (!d.draft) {{
    panel.innerHTML =
      '<div class="norm-note"><strong>Sin consulta requerida:</strong> Oferta ' + esc(d.quote_label) +
      ' (' + esc(d.status_label) + ') no tiene observaciones pendientes hacia el proveedor.</div>';
    return;
  }}
  const meta = getDraftMeta(d.quote_label);
  const resolvedBody = interpolateDraftBody(d.draft.body, meta);
  const hasBrackets = /\\[[^\\]]+\\]/.test(resolvedBody) || !meta.to.trim();

  panel.innerHTML =
    '<div class="hitl-notice"><strong>Control humano obligatorio:</strong> sin envío automático ni conexión SMTP. Este borrador está aislado y no revela montos ni nombres de competidores.</div>' +
    '<div class="draft-fields">' +
    '<div class="full"><label class="field-lbl" for="dr-to">Destinatario (correo del proveedor)</label>' +
    '<input id="dr-to" class="field-input" type="email" placeholder="ventas@proveedor.cl" value="' + esc(meta.to) + '"></div>' +
    '<div><label class="field-lbl" for="dr-name">Nombre del firmante</label>' +
    '<input id="dr-name" class="field-input" type="text" placeholder="Ej. Camila Rojas" value="' + esc(meta.name) + '"></div>' +
    '<div><label class="field-lbl" for="dr-role">Cargo / Unidad</label>' +
    '<input id="dr-role" class="field-input" type="text" placeholder="Ej. Ingeniería y Compras" value="' + esc(meta.role) + '"></div>' +
    '</div>' +
    '<div id="dr-guard" class="draft-guard"' + (hasBrackets ? '' : ' hidden') + '>Completa el destinatario y reemplaza los campos <code>[...]</code> antes de despachar desde tu cliente de correo.</div>' +
    '<div><h3 class="insp-section-hd">Asunto</h3><div class="mail-subj">' + esc(d.draft.subject) + '</div></div>' +
    '<div><h3 class="insp-section-hd">Cuerpo del borrador (' + esc(d.draft.draft_id) + ')</h3><pre class="mail-body" id="dr-preview">' + esc(resolvedBody) + '</pre></div>' +
    '<div class="btn-row">' +
    '<button type="button" class="btn" id="btn-copy-draft">Copiar texto</button>' +
    '<button type="button" class="btn primary" id="btn-dl-eml">Descargar .eml</button>' +
    '</div>';

  const toIn = document.getElementById('dr-to');
  const nameIn = document.getElementById('dr-name');
  const roleIn = document.getElementById('dr-role');
  const preview = document.getElementById('dr-preview');
  const guard = document.getElementById('dr-guard');

  const sync = () => {{
    const nextMeta = {{ to: toIn.value, name: nameIn.value, role: roleIn.value }};
    saveDraftMeta(d.quote_label, nextMeta);
    const bodyNow = interpolateDraftBody(d.draft.body, nextMeta);
    preview.textContent = bodyNow;
    guard.hidden = !(/\\[[^\\]]+\\]/.test(bodyNow) || !nextMeta.to.trim());
  }};
  toIn.addEventListener('input', sync);
  nameIn.addEventListener('input', sync);
  roleIn.addEventListener('input', sync);

  const copyBtn = document.getElementById('btn-copy-draft');
  copyBtn.addEventListener('click', () => copyTextSafe(preview.textContent, copyBtn, 'Cuerpo del borrador copiado.'));

  const dlBtn = document.getElementById('btn-dl-eml');
  dlBtn.addEventListener('click', () => {{
    const toVal = toIn.value.trim() || '[completar destinatario del proveedor]';
    const eml = [
      'Subject: ' + d.draft.subject,
      'To: ' + toVal,
      'X-Unsent: 1',
      'X-Draft-Status: DRAFT_NOT_SENT - requiere aprobacion humana',
      'Content-Type: text/plain; charset="utf-8"',
      'MIME-Version: 1.0',
      '',
      preview.textContent
    ].join('\\r\\n');
    downloadBlob(eml, 'message/rfc822', 'consulta_proveedor_' + d.quote_label + '.eml', dlBtn, 'Borrador .eml descargado (sin enviar).');
  }});
}}

function selectOffer(label, itab, openDrawer = false, syncHash = true, triggerEl = null) {{
  if (!DEC_MAP[label]) return;
  STATE.offer = label;
  STATE.focusLine = DEC_MAP[label].focus_line;
  STATE.prevItab = null;

  document.querySelectorAll('.cmp-row, .m-band').forEach(el => {{
    const active = el.dataset.offer === label;
    el.classList.toggle('selected', active);
    const btn = el.querySelector('.offer-btn');
    if (btn) btn.setAttribute('aria-pressed', active ? 'true' : 'false');
  }});

  if (STATE.view !== 'mesa') setView('mesa', false);
  renderInspector();
  if (itab) setInspectorTab(itab, false);
  if (openDrawer) openDrawerIfCompact(triggerEl);
  if (syncHash) pushHash();
  announce('Inspeccionando Oferta ' + label + '.');
}}

function applyFilter(bucket) {{
  STATE.filter = bucket;
  document.querySelectorAll('.flt-btn').forEach(b => {{
    b.setAttribute('aria-pressed', b.dataset.filter === bucket ? 'true' : 'false');
  }});
  let shown = 0;
  document.querySelectorAll('#compare-tbody .cmp-row').forEach(tr => {{
    const ok = bucket === 'ALL' || tr.dataset.bucket === bucket;
    tr.hidden = !ok;
    if (ok) shown++;
  }});
  document.getElementById('empty-filter-row').hidden = shown > 0;

  let mShown = 0;
  document.querySelectorAll('#mobile-cards .m-band').forEach(card => {{
    const ok = bucket === 'ALL' || card.dataset.bucket === bucket;
    card.hidden = !ok;
    if (ok) mShown++;
  }});
  document.getElementById('mobile-empty').hidden = mShown > 0;
  announce(shown + ' ofertas visibles.');
}}

const SORT_LABELS_ES = {{
  priority: 'prioridad de decisión',
  price: 'precio normalizado USD',
  delivery: 'plazo de entrega'
}};

function sortTable(key) {{
  if (STATE.sortKey === key) STATE.sortDir *= -1;
  else {{ STATE.sortKey = key; STATE.sortDir = 1; }}
  const tbody = document.getElementById('compare-tbody');
  const emptyRow = document.getElementById('empty-filter-row');
  const rows = Array.from(tbody.querySelectorAll('.cmp-row'));
  const attr = 'sort' + key.charAt(0).toUpperCase() + key.slice(1);
  rows.sort((a, b) => {{
    const aDup = a.dataset.isDup === '1' ? 1 : 0;
    const bDup = b.dataset.isDup === '1' ? 1 : 0;
    if (aDup !== bDup) return aDup - bDup;
    if (key === 'price') {{
      const aMiss = a.dataset.hasPrice === '1' ? 0 : 1;
      const bMiss = b.dataset.hasPrice === '1' ? 0 : 1;
      if (aMiss !== bMiss) return aMiss - bMiss;
    }} else if (key === 'delivery') {{
      const aMiss = a.dataset.hasDelivery === '1' ? 0 : 1;
      const bMiss = b.dataset.hasDelivery === '1' ? 0 : 1;
      if (aMiss !== bMiss) return aMiss - bMiss;
    }}
    const diff = (Number(a.dataset[attr]) - Number(b.dataset[attr])) * STATE.sortDir;
    if (diff !== 0) return diff;
    return Number(a.dataset.sortPriority) - Number(b.dataset.sortPriority);
  }});
  rows.forEach(r => tbody.insertBefore(r, emptyRow));

  document.querySelectorAll('#cmp-table thead th').forEach(th => {{
    const btn = th.querySelector('.sort-btn');
    if (!btn) return;
    const active = btn.dataset.sort === key;
    btn.dataset.active = active ? 'true' : 'false';
    th.setAttribute('aria-sort', active ? (STATE.sortDir === 1 ? 'ascending' : 'descending') : 'none');
  }});
  const dirEs = STATE.sortDir === 1 ? 'ascendente' : 'descendente';
  announce('Tabla ordenada por ' + (SORT_LABELS_ES[key] || key) + ' (' + dirEs + ').');
}}

function initGovernance() {{
  const key = STORAGE_PREFIX + 'gov-done';
  let doneSet = new Set();
  try {{ doneSet = new Set(JSON.parse(localStorage.getItem(key) || '[]')); }} catch (_) {{}}

  const updateCounts = () => {{
    const boxes = Array.from(document.querySelectorAll('.gov-cb'));
    const remaining = boxes.filter(b => !b.checked).length;
    const total = boxes.length;
    const done = total - remaining;
    const kpi = document.getElementById('kpi-pending-count');
    if (kpi) kpi.innerHTML = '<span>' + remaining + '</span> <span class="stat-unit">' + (remaining === 1 ? 'pendiente' : 'pendientes') + '</span>';
    const lbl = document.getElementById('gov-progress-label');
    if (lbl) {{
      const remTxt = remaining + (remaining === 1 ? ' pendiente' : ' pendientes');
      const doneTxt = done ? ' · ' + done + (done === 1 ? ' revisada' : ' revisadas') : '';
      lbl.textContent = remTxt + doneTxt + ' · envío automático deshabilitado';
    }}
  }};

  document.querySelectorAll('.gov-cb').forEach(cb => {{
    const id = cb.dataset.govCheck;
    if (doneSet.has(id)) {{
      cb.checked = true;
      cb.closest('.gov-row').classList.add('is-done');
    }}
    cb.addEventListener('change', () => {{
      const row = cb.closest('.gov-row');
      row.classList.toggle('is-done', cb.checked);
      if (cb.checked) doneSet.add(id); else doneSet.delete(id);
      try {{ localStorage.setItem(key, JSON.stringify(Array.from(doneSet))); }} catch (_) {{}}
      updateCounts();
    }});
  }});
  updateCounts();
}}

function pushHash() {{
  const next = STATE.view === 'mesa'
    ? '#mesa/' + encodeURIComponent(STATE.offer) + '/' + STATE.itab
    : '#' + STATE.view;
  if (location.hash !== next) {{
    try {{ history.replaceState(null, '', next); }} catch (_) {{}}
  }}
}}

function restoreFromHash() {{
  const raw = location.hash.replace(/^#/, '');
  if (!raw) return;
  const parts = raw.split('/');
  if (parts[0] === 'fuentes' || parts[0] === 'json') {{
    setView(parts[0], false);
  }} else if (parts[0] === 'mesa') {{
    setView('mesa', false);
    if (parts[1] && DEC_MAP[decodeURIComponent(parts[1])]) {{
      STATE.offer = decodeURIComponent(parts[1]);
    }}
    if (parts[2] && ['rules', 'source', 'draft'].includes(parts[2])) {{
      STATE.itab = parts[2];
    }}
  }}
}}

function syncMastheadOffset() {{
  const mh = document.querySelector('.masthead');
  if (mh) {{
    document.documentElement.style.setProperty('--masthead-h', Math.ceil(mh.getBoundingClientRect().height) + 'px');
  }}
}}
window.addEventListener('resize', syncMastheadOffset);
syncMastheadOffset();

bindTablist('.view-tab', btn => setView(btn.dataset.view));
bindTablist('.insp-tab', btn => setInspectorTab(btn.dataset.itab));

document.querySelectorAll('.flt-btn').forEach(btn => {{
  btn.addEventListener('click', () => applyFilter(btn.dataset.filter));
}});
document.getElementById('reset-filter-btn').addEventListener('click', () => applyFilter('ALL'));
document.getElementById('mobile-reset-btn').addEventListener('click', () => applyFilter('ALL'));

document.querySelectorAll('.sort-btn').forEach(btn => {{
  btn.addEventListener('click', () => sortTable(btn.dataset.sort));
}});

document.querySelectorAll('.cmp-row').forEach(tr => {{
  tr.addEventListener('click', (ev) => {{
    if (ev.target.closest('a, input')) return;
    selectOffer(tr.dataset.offer, null, true, true, tr.querySelector('.offer-btn'));
  }});
}});

document.querySelectorAll('[data-select-offer]').forEach(btn => {{
  btn.addEventListener('click', (ev) => {{
    ev.stopPropagation();
    selectOffer(btn.dataset.selectOffer, btn.dataset.inspectorTab || null, btn.dataset.openDrawer === '1', true, btn);
  }});
}});

document.querySelectorAll('[data-jump-offer]').forEach(btn => {{
  btn.addEventListener('click', () => selectOffer(btn.dataset.jumpOffer, 'source', true, true, btn));
}});

document.querySelectorAll('[data-copy-sha]').forEach(btn => {{
  btn.addEventListener('click', () => copyTextSafe(btn.dataset.copySha, btn, 'Hash SHA-256 completo copiado.'));
}});

document.getElementById('btn-close-drawer').addEventListener('click', closeDrawer);
document.getElementById('btn-export-csv').addEventListener('click', function() {{ exportCsv(this); }});
document.getElementById('btn-print').addEventListener('click', () => window.print());

document.getElementById('btn-copy-json').addEventListener('click', function() {{
  copyTextSafe(JSON.stringify(AUDIT, null, 2), this, 'Audit log JSON copiado.');
}});
document.getElementById('btn-download-json').addEventListener('click', function() {{
  downloadBlob(JSON.stringify(AUDIT, null, 2), 'application/json', 'audit_log_' + UI.rfq_id + '.json', this, 'audit_log.json descargado.');
}});

const srcSearch = document.getElementById('src-search');
if (srcSearch) {{
  srcSearch.addEventListener('input', () => {{
    const q = srcSearch.value.trim().toLowerCase();
    document.querySelectorAll('#src-grid .src-sheet').forEach(card => {{
      card.hidden = q && !card.dataset.search.includes(q);
    }});
  }});
}}

const jsonSearch = document.getElementById('json-search');
const jsonFullText = JSON.stringify(AUDIT, null, 2);
if (jsonSearch) {{
  jsonSearch.addEventListener('input', () => {{
    const q = jsonSearch.value.trim().toLowerCase();
    const pre = document.getElementById('audit-json-view');
    if (!q) {{ pre.textContent = jsonFullText; return; }}
    const matched = jsonFullText.split('\\n').filter(l => l.toLowerCase().includes(q));
    pre.textContent = matched.length ? matched.join('\\n') : '// Sin coincidencias para "' + jsonSearch.value + '"';
  }});
}}

document.addEventListener('keydown', (ev) => {{
  const tag = (ev.target && ev.target.tagName) || '';
  if (ev.key === 'Escape') {{
    closeDrawer();
    return;
  }}
  if (tag === 'INPUT' || tag === 'TEXTAREA' || ev.metaKey || ev.ctrlKey || ev.altKey) return;
  if (ev.key === '1') setView('mesa');
  else if (ev.key === '2' && UI.has_sources) setView('fuentes');
  else if (ev.key === '3') setView('json');
}});

restoreFromHash();
initGovernance();
selectOffer(STATE.offer, STATE.itab, false, false);
</script>
</body>
</html>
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
    """Escribe auditoría JSON, reportes MD/HTML/CSV, fuentes WOFF2 locales y un borrador por proveedor."""
    output_dir.mkdir(parents=True, exist_ok=True)
    pkg_fonts = Path(__file__).resolve().parent / "fonts"
    if pkg_fonts.is_dir():
        out_fonts = output_dir / "fonts"
        out_fonts.mkdir(parents=True, exist_ok=True)
        for wf in pkg_fonts.glob("*.woff2"):
            shutil.copy2(wf, out_fonts / wf.name)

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
