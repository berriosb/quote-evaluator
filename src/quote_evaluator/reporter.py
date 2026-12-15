from __future__ import annotations

import csv
import html
import json
from datetime import datetime
from decimal import Decimal
from email.message import EmailMessage
from pathlib import Path

from quote_evaluator.fmt import FIELD_LABELS_ES, es_num, usd
from quote_evaluator.models import DecisionRecord, EvaluationResult, QuoteStatus, RuleOutcome

_STATUS_INFO = {
    QuoteStatus.ELIGIBLE: ("Elegible", "ok", "closed"),
    QuoteStatus.OBSERVED_MISSING_DATA: ("Observada · faltan datos", "warn", "warn"),
    QuoteStatus.HOLD_TECHNICAL_AMBIGUITY: ("En aclaración técnica", "hold", "open"),
    QuoteStatus.REJECTED_UNDER_SPEC: ("Rechazada · bajo requisito", "err", "err"),
    QuoteStatus.DUPLICATE: ("Duplicado", "dup", "dup"),
    QuoteStatus.BLOCKED_ERROR: ("Bloqueada · error de datos", "err", "err"),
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
    "%3Crect%20width='32'%20height='32'%20rx='4'%20fill='%23102338'/%3E"
    "%3Cpath%20d='M5%2016h7m8%200h7m-15%200l7-6'%20stroke='%23F8FAFC'%20stroke-width='2.4'%20stroke-linecap='round'/%3E"
    "%3Ccircle%20cx='12'%20cy='16'%20r='2.2'%20fill='%2338BDF8'/%3E"
    "%3Ccircle%20cx='20'%20cy='16'%20r='2.2'%20fill='%2338BDF8'/%3E"
    "%3C/svg%3E"
)


def _svg_circuit(kind: str) -> str:
    if kind == "closed":
        return (
            "<svg class='ico' width='16' height='16' viewBox='0 0 16 16' fill='none' aria-hidden='true'>"
            "<path d='M1 8H15' stroke='currentColor' stroke-width='1.75' stroke-linecap='round'/>"
            "<circle cx='8' cy='8' r='3' fill='currentColor'/>"
            "</svg>"
        )
    if kind == "open":
        return (
            "<svg class='ico' width='16' height='16' viewBox='0 0 16 16' fill='none' aria-hidden='true'>"
            "<path d='M1 8H5M11 8H15M5 8L10.5 3.5' stroke='currentColor' stroke-width='1.75' stroke-linecap='round'/>"
            "<circle cx='5' cy='8' r='1.5' fill='currentColor'/>"
            "<circle cx='11' cy='8' r='1.5' fill='currentColor'/>"
            "</svg>"
        )
    if kind == "warn":
        return (
            "<svg class='ico' width='16' height='16' viewBox='0 0 16 16' fill='none' aria-hidden='true'>"
            "<path d='M1 8H5M11 8H15' stroke='currentColor' stroke-width='1.75' stroke-linecap='round'/>"
            "<circle cx='8' cy='8' r='3' stroke='currentColor' stroke-width='1.75'/>"
            "</svg>"
        )
    if kind == "err":
        return (
            "<svg class='ico' width='16' height='16' viewBox='0 0 16 16' fill='none' aria-hidden='true'>"
            "<path d='M1 8H4.5M11.5 8H15M6 6L10 10M10 6L6 10' stroke='currentColor' stroke-width='1.75' stroke-linecap='round'/>"
            "</svg>"
        )
    return (
        "<svg class='ico' width='16' height='16' viewBox='0 0 16 16' fill='none' aria-hidden='true'>"
        "<path d='M2 8H14' stroke='currentColor' stroke-width='1.6' stroke-dasharray='2.5 2.5' stroke-linecap='round'/>"
        "</svg>"
    )


def _svg_mark(kind: str) -> str:
    if kind == "check":
        return (
            "<svg width='12' height='12' viewBox='0 0 12 12' fill='none' aria-hidden='true'>"
            "<path d='M2.5 6.3L4.8 8.6L9.5 3.4' stroke='currentColor' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'/>"
            "</svg>"
        )
    if kind == "alert":
        return (
            "<svg width='12' height='12' viewBox='0 0 12 12' fill='none' aria-hidden='true'>"
            "<path d='M6 2.5V6.6' stroke='currentColor' stroke-width='1.8' stroke-linecap='round'/>"
            "<circle cx='6' cy='9.2' r='1' fill='currentColor'/>"
            "</svg>"
        )
    if kind == "pause":
        return (
            "<svg width='12' height='12' viewBox='0 0 12 12' fill='none' aria-hidden='true'>"
            "<path d='M4.2 3V9M7.8 3V9' stroke='currentColor' stroke-width='1.8' stroke-linecap='round'/>"
            "</svg>"
        )
    return (
        "<svg width='12' height='12' viewBox='0 0 12 12' fill='none' aria-hidden='true'>"
        "<path d='M3.2 3.2L8.8 8.8M8.8 3.2L3.2 8.8' stroke='currentColor' stroke-width='1.8' stroke-linecap='round'/>"
        "</svg>"
    )


_ICO_ARROW_R = (
    "<svg class='ico' width='13' height='13' viewBox='0 0 16 16' fill='none' aria-hidden='true'>"
    "<path d='M3.5 8H12.5M9 4.5L12.5 8L9 11.5' stroke='currentColor' stroke-width='1.7' stroke-linecap='round' stroke-linejoin='round'/>"
    "</svg>"
)
_ICO_ARROW_L = (
    "<svg class='ico' width='13' height='13' viewBox='0 0 16 16' fill='none' aria-hidden='true'>"
    "<path d='M12.5 8H3.5M7 4.5L3.5 8L7 11.5' stroke='currentColor' stroke-width='1.7' stroke-linecap='round' stroke-linejoin='round'/>"
    "</svg>"
)
_ICO_CHEVRON = (
    "<svg class='ico chev-ico' width='14' height='14' viewBox='0 0 16 16' fill='none' aria-hidden='true'>"
    "<path d='M4 6L8 10L12 6' stroke='currentColor' stroke-width='1.7' stroke-linecap='round' stroke-linejoin='round'/>"
    "</svg>"
)
_ICO_CHEV_R = (
    "<svg class='ico' width='16' height='16' viewBox='0 0 24 24' fill='none' aria-hidden='true'>"
    "<path d='M9 6l6 6-6 6' stroke='currentColor' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'/>"
    "</svg>"
)
_ICO_SORT = (
    "<svg class='ico sort-ico' width='13' height='13' viewBox='0 0 16 16' fill='none' aria-hidden='true'>"
    "<path class='sort-up' d='M5.5 6.5L8 4L10.5 6.5' stroke='currentColor' stroke-width='1.65' stroke-linecap='round' stroke-linejoin='round'/>"
    "<path class='sort-dn' d='M5.5 9.5L8 12L10.5 9.5' stroke='currentColor' stroke-width='1.65' stroke-linecap='round' stroke-linejoin='round'/>"
    "</svg>"
)


def _ico24(path: str, size: int = 18) -> str:
    """Icono de línea 24x24 (trazo 2) para tarjetas KPI y de método."""
    return (
        f"<svg class='ico' width='{size}' height='{size}' viewBox='0 0 24 24' fill='none' "
        f"stroke='currentColor' stroke-width='2' stroke-linecap='round' stroke-linejoin='round' aria-hidden='true'>"
        f"<path d='{path}'/></svg>"
    )


_ICO_KPI_MONEY = _ico24("M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6")
_ICO_KPI_DOCS = _ico24("M8 8h12v12H8zM16 8V4H4v12h4")
_ICO_KPI_CLOCK = _ico24("M12 8v4l3 2M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0z")
_ICO_KPI_CHART = _ico24("M3 3v18h18M7 15l4-4 3 3 5-6")
_ICO_METHOD_BOLT = _ico24("M13 2L4 14h7l-1 8 9-12h-7l1-8z", 15)
_ICO_METHOD_FX = _ico24("M7 7h11l-3-3M17 17H6l3 3", 15)
_ICO_METHOD_HASH = _ico24("M4 9h16M4 15h16M10 3L8 21M16 3l-2 18", 15)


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
        return ("Base", "ok", 0.0)
    diff = dec.normalized_price_usd - baseline.normalized_price_usd
    star = "*" if dec.status == QuoteStatus.HOLD_TECHNICAL_AMBIGUITY else ""
    if diff < 0:
        tone = "hold" if dec.status == QuoteStatus.HOLD_TECHNICAL_AMBIGUITY else "ok"
        return (f"−{usd(abs(diff))}{star}", tone, float(diff))
    if diff > 0:
        return (f"+{usd(diff)}{star}", "warn" if dec.status == QuoteStatus.OBSERVED_MISSING_DATA else "muted", float(diff))
    return (f"USD 0{star}", "muted", 0.0)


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
            "<div class='panel-box empty-box'>"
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

    cards: list[str] = []
    for fname in ordered_files:
        raw_text = source_texts[fname]
        dec = decision_by_file.get(fname)
        sha_full = dec.document_sha256 if dec else ""
        sha_short = sha_full[:16] if sha_full else "—"
        if dec and dec.duplicate_of:
            badge_html = f"<span class='st-tag tone-dup'>Copia exacta de {e(dec.duplicate_of)}</span>"
        elif dec:
            st_label, tone, _ = _STATUS_INFO[dec.status]
            badge_html = f"<span class='st-tag tone-{tone}'>{e(st_label)}</span>"
        else:
            badge_html = ""

        cited = cited_lines_by_file.get(fname, set())
        line_rows: list[str] = []
        for idx, line in enumerate(raw_text.splitlines(), start=1):
            is_cited = idx in cited
            cls = "src-line cited" if is_cited else "src-line"
            dot = "<span class='ln-dot' aria-hidden='true'></span><span class='sr-only'>Línea citada: </span>" if is_cited else ""
            line_rows.append(
                f"<div class='{cls}' id='fullsrc-{e(fname)}-L{idx}' data-file='{e(fname)}' data-line='{idx}'>"
                f"<span class='ln'>{dot}{idx}</span>"
                f"<span class='lc'>{e(line) if line else ' '}</span>"
                f"</div>"
            )
        copy_sha_btn = (
            f"<button type='button' class='mini-btn' data-copy-sha='{e(sha_full)}' data-label='Copiar SHA-256' title='Copiar SHA-256 completo'>"
            f"SHA-256 {e(sha_short)}…</button>"
            if sha_full
            else ""
        )
        inspect_btn = (
            f"<button type='button' class='link-btn' data-jump-offer='{e(dec.quote_label)}'><span>Ver en inspector</span>{_ICO_ARROW_R}</button>"
            if dec
            else ""
        )
        cards.append(
            f"<article class='panel-box src-card' id='doc-{e(fname)}' data-search='{e((fname + ' ' + raw_text).lower())}'>"
            f"<div class='src-head'>"
            f"<div class='src-head-main'><h3 class='file-title'>{e(fname)}</h3> {badge_html}</div>"
            f"<div class='src-head-actions'>{copy_sha_btn}{inspect_btn}</div>"
            f"</div>"
            f"<div class='src-body'>{''.join(line_rows)}</div>"
            f"</article>"
        )
    return f"<div class='src-grid' id='src-grid'>{''.join(cards)}</div>"


def render_html_report(
    result: EvaluationResult,
    source_texts: dict[str, str] | None = None,
    demo_mode: bool | None = None,
) -> str:
    """Genera un único archivo HTML autocontenido con inspector contextual de evidencia."""
    rfq = result.rfq
    e = html.escape
    has_sources = bool(source_texts)
    is_demo = demo_mode if demo_mode is not None else ("FICTICIO" in rfq.rfq_id.upper())

    decisions_sorted = sorted(result.decisions, key=_decision_sort_key)
    draft_by_label = {dr.quote_label: dr for dr in result.drafts}

    eligible_bids = [d for d in decisions_sorted if d.status == QuoteStatus.ELIGIBLE]
    ranked_bids = [d for d in decisions_sorted if d.rank is not None]
    baseline = eligible_bids[0] if eligible_bids else (ranked_bids[0] if ranked_bids else None)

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

    # Titular y resumen conciso derivados dinámicamente (sin hardcodear caso ficticio)
    if baseline and baseline.status == QuoteStatus.ELIGIBLE:
        verdict_kicker = "Adjudicable hoy"
        verdict_kicker_tone = "ok"
    elif baseline:
        verdict_kicker = "Mejor referencia parcial"
        verdict_kicker_tone = _STATUS_INFO[baseline.status][1]
    else:
        verdict_kicker = "Sin oferta adjudicable hoy"
        verdict_kicker_tone = "hold"

    hero_offer_line = f"Oferta {baseline.quote_label} · {baseline.supplier_name}" if baseline else "Ninguna oferta evaluable"
    hero_price = usd(baseline.normalized_price_usd) if baseline else "—"

    hero_chips: list[str] = []
    if baseline:
        if baseline.status == QuoteStatus.ELIGIBLE:
            hero_chips.append("<span class='chip tone-ok'>Completa</span>")
        if baseline.delivery_days is not None:
            hero_chips.append(f"<span class='chip tone-ink'>Entrega {baseline.delivery_days} días</span>")
        if baseline.warranty_months is not None:
            hero_chips.append(f"<span class='chip tone-ink'>Garantía {baseline.warranty_months} meses</span>")
    hero_chips_html = "".join(hero_chips)

    req_txt = f"≥ {es_num(rfq.required_power_value)} {rfq.required_power_unit} {rfq.required_power_regime}"
    if baseline and baseline.status == QuoteStatus.ELIGIBLE:
        if len(eligible_bids) == 1:
            hero_copy = f"Es la única oferta completa que cumple {req_txt} con todas las reglas en verde."
        else:
            hero_copy = (
                f"Es la oferta completa mejor posicionada entre {len(eligible_bids)} elegibles "
                f"que cumplen {req_txt}."
            )
    elif baseline:
        hero_copy = (
            f"Ninguna oferta es adjudicable hoy: Oferta {baseline.quote_label} queda como mejor "
            f"referencia parcial ({_STATUS_INFO[baseline.status][0].lower()})."
        )
    else:
        hero_copy = "Ninguna oferta cumple los requisitos de esta solicitud; se requieren aclaraciones antes de decidir."
    hero_copy += " La decisión final la toma una persona: el sistema no adjudica ni envía correos."

    summary_parts: list[str] = []
    if held_cheaper is not None and savings_amount is not None:
        lead_note = ""
        if baseline and baseline.delivery_days is not None and held_cheaper.delivery_days is not None:
            diff_d = baseline.delivery_days - held_cheaper.delivery_days
            if diff_d > 0:
                lead_note = f" y {diff_d} días más rápida"
        pwr_txt = held_cheaper.reported_power_display or "potencia sin régimen"
        summary_parts.append(
            f"<strong>Oferta {e(held_cheaper.quote_label)}</strong> es "
            f"<span class='mono tone-hold-text'>{e(usd(savings_amount))}</span> <span class='tone-hold-text strong'>más económica</span>{e(lead_note)}, "
            f"pero reportó <span class='mono'>{e(pwr_txt)}</span> (sin equivalencia a <span class='mono'>{e(rfq.required_power_unit)} {e(rfq.required_power_regime)}</span>)."
        )
    observed_others = [
        d for d in decisions_sorted
        if d.status == QuoteStatus.OBSERVED_MISSING_DATA and (held_cheaper is None or d.quote_label != held_cheaper.quote_label)
    ]
    for obs in observed_others[:2]:
        miss_names = ", ".join(FIELD_LABELS_ES.get(m.field, m.field) for m in obs.missing) or "datos comerciales"
        summary_parts.append(
            f"<strong>Oferta {e(obs.quote_label)}</strong> cumple potencia "
            f"(<span class='mono'>{e(usd(obs.normalized_price_usd))}</span>) y solo falta confirmar {e(miss_names)}."
        )
    dups = [d for d in decisions_sorted if d.status == QuoteStatus.DUPLICATE]
    if dups:
        dup_list = ", ".join(f"<span class='mono'>{e(d.quote_label)}</span> (copia de {e(d.duplicate_of or '')})" for d in dups)
        summary_parts.append(f"Excluida por duplicado <span class='mono'>SHA-256</span>: {dup_list}.")
    if not summary_parts:
        summary_parts.append(e(result.recommendation))
    summary_html = " ".join(summary_parts)

    # Métricas de decisión (3 figuras de negocio, cero telemetría de costo IA aquí)
    if held_cheaper is not None and savings_amount is not None:
        kpi1_label = "Ahorro en aclaración"
        kpi1_val = usd(savings_amount)
        kpi1_tone = "hold"
        kpi1_sub = f"Oferta {held_cheaper.quote_label}" + (f" · {held_cheaper.delivery_days} días" if held_cheaper.delivery_days is not None else "")
    else:
        kpi1_label = "Requisito mínimo"
        kpi1_val = f"≥ {es_num(rfq.required_power_value)} {rfq.required_power_unit} {rfq.required_power_regime}"
        kpi1_tone = "ink"
        kpi1_sub = "Norma ISO 8528-1 estricta"

    dup_count = sum(1 for d in decisions_sorted if d.status == QuoteStatus.DUPLICATE)
    kpi2_sub = (
        f"{dup_count} duplicado filtrado por SHA-256"
        if dup_count == 1
        else f"{dup_count} duplicados filtrados por SHA-256" if dup_count > 1 else "Sin duplicados detectados"
    )
    pending_count = len(result.pending_approvals)
    draft_count = len(result.drafts)
    kpi3_sub = (
        f"{draft_count} consulta{'s' if draft_count != 1 else ''} aislada{'s' if draft_count != 1 else ''} · sin SMTP"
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

    # Contadores por bucket (<=4 filtros)
    bucket_counts = {"ALL": len(decisions_sorted), "ELIGIBLE": 0, "ACTION": 0, "EXCLUDED": 0}
    for d in decisions_sorted:
        b = _STATUS_BUCKET.get(d.status, "EXCLUDED")
        bucket_counts[b] += 1

    default_offer_label = decisions_sorted[0].quote_label if decisions_sorted else ""

    # Construir filas de tabla (desktop) y tarjetas (móvil) + metadata JS
    table_rows: list[str] = []
    mobile_cards: list[str] = []
    ui_decisions: list[dict[str, object]] = []

    for idx, d in enumerate(decisions_sorted):
        st_label, tone, circuit_kind = _STATUS_INFO[d.status]
        bucket = _STATUS_BUCKET.get(d.status, "EXCLUDED")
        delta_txt, delta_tone, delta_num = _delta_info(d, baseline)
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
            QuoteStatus.OBSERVED_MISSING_DATA: "Observada",
            QuoteStatus.HOLD_TECHNICAL_AMBIGUITY: "En aclaración",
            QuoteStatus.REJECTED_UNDER_SPEC: "Rechazada",
            QuoteStatus.DUPLICATE: "Duplicado",
            QuoteStatus.BLOCKED_ERROR: "Bloqueada",
        }[d.status]

        rule_dots_html: list[str] = []
        rule_items_js: list[dict[str, str]] = []
        for chk in d.rule_checks:
            r_title, r_short = _RULE_TITLES_ES.get(chk.rule_id, (chk.rule_id, chk.rule_id[:1]))
            out_label, out_tone, out_mark = _OUTCOME_META[chk.outcome]
            rule_dots_html.append(
                f"<span class='rule-dot tone-{out_tone}' role='img' aria-label='{e(r_title)}: {e(out_label)}' "
                f"title='{e(chk.rule_id)} · {e(r_title)}: {e(out_label)} — {e(chk.detail)}'>"
                f"{_svg_mark(out_mark)}</span>"
            )
            rule_items_js.append({
                "rule_id": chk.rule_id,
                "title": r_title,
                "short": r_short,
                "outcome_label": out_label,
                "tone": out_tone,
                "mark": out_mark,
                "detail": chk.detail,
            })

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

        rank_html = (
            f"<span class='rank-plate rank-1'>#{d.rank}</span>"
            if d.rank == 1
            else (f"<span class='rank-plate'>#{d.rank}</span>" if d.rank is not None else "<span class='rank-dash'>—</span>")
        )
        sel_cls = " selected" if is_sel else ""
        dup_cls = " is-dup" if is_dup else ""
        price_num = float(d.normalized_price_usd) if d.normalized_price_usd is not None else 9e15
        unit_num = float(d.usd_per_kw_cop) if d.usd_per_kw_cop is not None else 9e15
        deliv_num = d.delivery_days if d.delivery_days is not None else 999999
        deliv_txt = f"{d.delivery_days} d" if d.delivery_days is not None else "—"
        code_meta = f"{d.quote_code} · " if d.quote_code else ""
        price_sub_html = f"<div class='cell-sub'>{price_sub}</div>" if price_sub else ""
        price_sub_span = f"<span class='cell-sub'>{price_sub}</span>" if price_sub else ""

        table_rows.append(
            f"<tr class='cmp-row{sel_cls}{dup_cls}' data-offer='{e(d.quote_label)}' data-bucket='{e(bucket)}' "
            f"data-status='{e(d.status.value)}' data-sort-priority='{idx}' data-sort-price='{price_num}' "
            f"data-sort-delta='{delta_num}' data-sort-unit='{unit_num}' data-sort-delivery='{deliv_num}'>"
            f"<td class='col-offer'>"
            f"<div class='offer-cell'>"
            f"{rank_html}"
            f"<div class='offer-id'>"
            f"<button type='button' class='offer-btn' data-select-offer='{e(d.quote_label)}' aria-pressed='{'true' if is_sel else 'false'}'>"
            f"Oferta {e(d.quote_label)}</button>"
            f"<div class='cell-sub'>{e(d.supplier_name)} · {e(warranty_txt)}</div>"
            f"</div></div></td>"
            f"<td class='nowrap'><span class='st-tag tone-{tone}' title='{e(st_label)}'>{_svg_circuit(circuit_kind)}<span>{e(short_st_label)}</span></span></td>"
            f"<td class='nowrap'><div class='mono strong'>{e(d.reported_power_display or '—')}</div><div class='cell-sub'>{e(pwr_sub)}</div></td>"
            f"<td class='r nowrap'><div class='mono strong'>{e(usd(d.normalized_price_usd))}</div>"
            f"{price_sub_html}</td>"
            f"<td class='r nowrap'><div class='mono strong tone-{delta_tone}-text'>{e(delta_txt)}</div>"
            f"<div class='cell-sub'>Entrega: <span class='mono'>{e(deliv_txt)}</span></div></td>"
            f"<td class='c nowrap'><div class='rule-strip'>{''.join(rule_dots_html)}</div></td>"
            f"</tr>"
        )

        mobile_cards.append(
            f"<article class='m-card{sel_cls}{dup_cls}' data-offer='{e(d.quote_label)}' data-bucket='{e(bucket)}' data-status='{e(d.status.value)}'>"
            f"<div class='m-card-top'>"
            f"<div class='m-card-id'>{rank_html}<div><div class='m-title'>Oferta {e(d.quote_label)} · {e(d.supplier_name)}</div>"
            f"<div class='cell-sub mono'>{e(code_meta)}{e(d.source_file)}</div></div></div>"
            f"<span class='st-tag tone-{tone}'>{_svg_circuit(circuit_kind)}<span>{e(st_label)}</span></span>"
            f"</div>"
            f"<div class='m-metrics'>"
            f"<div><span class='m-lbl'>Precio USD</span><strong class='mono'>{e(usd(d.normalized_price_usd))}</strong>"
            f"{price_sub_span}</div>"
            f"<div><span class='m-lbl'>Delta vs #1</span><strong class='mono tone-{delta_tone}-text'>{e(delta_txt)}</strong></div>"
            f"<div><span class='m-lbl'>Potencia</span><strong class='mono'>{e(d.reported_power_display or '—')}</strong><span class='cell-sub'>{e(pwr_sub)}</span></div>"
            f"<div><span class='m-lbl'>Entrega / Garantía</span><strong class='mono'>{e(deliv_txt)}</strong><span class='cell-sub'>{e(warranty_txt)}</span></div>"
            f"</div>"
            f"<div class='m-card-foot'>"
            f"<div class='rule-strip'>{''.join(rule_dots_html)}</div>"
            f"<button type='button' class='m-inspect-btn' data-select-offer='{e(d.quote_label)}' data-open-drawer='1'><span>Inspeccionar evidencia</span>{_ICO_ARROW_R}</button>"
            f"</div></article>"
        )

        # Nota contextual dinámica para el inspector (solo si aplica a esta oferta)
        context_note = ""
        if d.status == QuoteStatus.HOLD_TECHNICAL_AMBIGUITY:
            context_note = (
                f"Bajo norma ISO 8528-1, el motor no convierte ni asume factor de potencia entre "
                f"{d.reported_power_display or 'la potencia declarada'} y el requisito "
                f"{es_num(rfq.required_power_value)} {rfq.required_power_unit} {rfq.required_power_regime}. "
                f"La oferta permanece retenida hasta recibir confirmación del fabricante."
            )
        elif d.status == QuoteStatus.DUPLICATE:
            dup_reason = "copia exacta byte a byte (mismo SHA-256)" if d.duplicate_type == "EXACT_DOCUMENT" else "contenido comercial equivalente"
            context_note = f"Excluida automáticamente del ranking por ser {dup_reason} respecto de Oferta {d.duplicate_of}. Se conserva íntegra en auditoría."
        elif d.status == QuoteStatus.OBSERVED_MISSING_DATA:
            context_note = "Cumple el requisito técnico mínimo, pero queda observada hasta completar los antecedentes comerciales faltantes mediante consulta HITL."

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
            "circuit": circuit_kind,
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

    # Cola de gobernanza accionable (enlazada al inspector + checklist local)
    gov_items: list[str] = []
    for act in result.pending_approvals:
        has_dr = act.quote_label in draft_by_label
        target_tab = "draft" if has_dr else "rules"
        cta_txt = f"Abrir borrador {act.quote_label}" if has_dr else f"Inspeccionar oferta {act.quote_label}"
        gov_items.append(
            f"<div class='gov-row' data-gov-id='{e(act.action_id)}'>"
            f"<label class='gov-check'>"
            f"<input type='checkbox' class='gov-cb' data-gov-check='{e(act.action_id)}' aria-label='Marcar {e(act.action_id)} como revisada'/>"
            f"</label>"
            f"<div class='gov-main'>"
            f"<div class='gov-role-line'><span class='gov-code mono'>{e(act.action_id)}</span><span class='gov-role'>{e(act.owner_role)}</span></div>"
            f"<div class='gov-text'>{e(act.summary)}</div>"
            f"</div>"
            f"<button type='button' class='link-btn gov-cta' data-select-offer='{e(act.quote_label)}' data-inspector-tab='{target_tab}' data-open-drawer='1'><span>{e(cta_txt)}</span>{_ICO_ARROW_R}</button>"
            f"</div>"
        )
    gov_html = "".join(gov_items) or "<p class='muted'>Sin acciones de aprobación pendientes.</p>"

    # Notas dinámicas de criterio técnico (cero hardcodeo del caso ficticio)
    method_cards_data = [
        (
            _ICO_METHOD_BOLT,
            "Potencia ISO 8528-1",
            f"Mínimo ≥ {es_num(rfq.required_power_value)} {rfq.required_power_unit} {rfq.required_power_regime}. "
            "No se convierten unidades ni regímenes distintos sin ficha del fabricante.",
        ),
        (
            _ICO_METHOD_FX,
            "Normalización cambiaria",
            f"{fx_label} ({rfq.exchange_rate_note or 'tasa configurada en la RFQ'}), "
            "con aritmética exacta Decimal.",
        ),
        (
            _ICO_METHOD_HASH,
            "Deduplicación y trazabilidad",
            "Huella SHA-256 y cita de archivo y línea antes del ranking "
            "(completas → menor precio → menor plazo; USD/kW es informativo).",
        ),
    ]
    method_cards_html = "".join(
        f"<div class='card method-card'>"
        f"<div class='method-head'><span class='method-ico'>{ico}</span><h3>{e(title)}</h3></div>"
        f"<p>{e(body)}</p></div>"
        for ico, title, body in method_cards_data
    )

    warnings_html = ""
    if result.warnings:
        warnings_html = (
            "<div class='panel-box warn-panel' role='alert'>"
            "<h3>Advertencias de ejecución</h3><ul>"
            + "".join(f"<li>{e(w)}</li>" for w in result.warnings)
            + "</ul></div>"
        )

    # Pre-render del Inspector inicial (para SSR / print / no-JS)
    default_insp = ui_decisions[0] if ui_decisions else None
    if default_insp:
        insp_init_title = f"Oferta {default_insp['quote_label']} · {default_insp['supplier_name']}"
        insp_init_badge = f"<span class='st-tag tone-{default_insp['tone']}'>{e(str(default_insp['status_label']))}</span>"
        insp_init_meta = f"{default_insp['source_file']} · SHA-256 {str(default_insp['sha256'])[:16]}…"
    else:
        insp_init_title = "Inspector de evidencia"
        insp_init_badge = ""
        insp_init_meta = "Selecciona una cotización para auditar."

    # Resumen imprimible de auditoría (solo visible en @media print)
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

    # Comparación rápida: una fila por oferta, barra proporcional al precio normalizado
    priced = [d.normalized_price_usd for d in decisions_sorted if d.normalized_price_usd is not None]
    max_price = max(priced) if priced else None
    has_hold_priced = False
    quick_rows: list[str] = []
    for d in decisions_sorted:
        _, tone, _ = _STATUS_INFO[d.status]
        if d.status == QuoteStatus.ELIGIBLE:
            q_label = "Completa y verificable"
        elif d.status == QuoteStatus.OBSERVED_MISSING_DATA:
            miss = ", ".join(FIELD_LABELS_ES.get(m.field, m.field) for m in d.missing)
            q_label = f"Cumple potencia · falta {miss}" if miss else "Cumple potencia · faltan datos"
        elif d.status == QuoteStatus.HOLD_TECHNICAL_AMBIGUITY:
            q_label = f"{d.reported_power_display or 'Potencia sin régimen'} · no comparable aún"
        elif d.status == QuoteStatus.DUPLICATE:
            q_label = f"Excluida · duplicado SHA-256 de {d.duplicate_of or 'otra oferta'}"
        elif d.status == QuoteStatus.REJECTED_UNDER_SPEC:
            q_label = f"Bajo requisito mínimo ({es_num(rfq.required_power_value)} {rfq.required_power_unit})"
        else:
            q_label = "Bloqueada · error de datos"

        price_txt = "—"
        price_cls = "quick-price mono muted"
        if d.normalized_price_usd is not None and max_price:
            pct = float(d.normalized_price_usd / max_price) * 100.0
            decimals = 0 if d.normalized_price_usd == d.normalized_price_usd.to_integral_value() else 2
            price_txt = es_num(d.normalized_price_usd, decimals)
            fill_cls = "quick-fill" if tone == "ok" else f"quick-fill tone-{tone}"
            bar_html = f"<span class='quick-bar'><span class='{fill_cls}' style='width:{pct:.1f}%'></span></span>"
            price_cls = f"quick-price mono tone-{tone}-text" if tone != "ok" else "quick-price mono"
            if d.status == QuoteStatus.HOLD_TECHNICAL_AMBIGUITY:
                price_txt += "*"
                has_hold_priced = True
        else:
            bar_html = "<span class='quick-bar is-empty'></span>"

        quick_rows.append(
            f"<button type='button' class='quick-row' data-select-offer='{e(d.quote_label)}' "
            f"aria-pressed='{'true' if d.quote_label == default_offer_label else 'false'}' "
            f"aria-label='Inspeccionar Oferta {e(d.quote_label)}'>"
            f"<span class='quick-badge tone-{tone}'>{e(d.quote_label)}</span>"
            f"<span class='quick-label'>{e(q_label)}</span>"
            f"{bar_html}"
            f"<span class='{price_cls}'>{e(price_txt)}</span>"
            f"</button>"
        )

    quick_note_html = ""
    hold_priced = [
        d for d in decisions_sorted
        if d.status == QuoteStatus.HOLD_TECHNICAL_AMBIGUITY and d.normalized_price_usd is not None
    ]
    if hold_priced:
        h = hold_priced[0]
        bits: list[str] = []
        if (
            baseline is not None
            and baseline.normalized_price_usd is not None
            and h.normalized_price_usd < baseline.normalized_price_usd
        ):
            bits.append(f"{usd(baseline.normalized_price_usd - h.normalized_price_usd)} más económica")
            if (
                baseline.delivery_days is not None
                and h.delivery_days is not None
                and baseline.delivery_days > h.delivery_days
            ):
                bits.append(f"{baseline.delivery_days - h.delivery_days} días más rápida")
        lead = " y ".join(bits)
        quick_note_html = (
            f"<p class='quick-note'>* {e(lead + ', ') if lead else ''}pero no se puede comparar "
            f"hasta que el proveedor confirme {e(rfq.required_power_unit)} {e(rfq.required_power_regime)}.</p>"
        )

    # Cuatro tarjetas KPI accionables
    def _kpi_card(icon_svg: str, tone: str, label: str, value_html: str, sub: str, attrs: str) -> str:
        return (
            f"<button type='button' class='kpi card' {attrs}>"
            f"<span class='kpi-ico tone-{tone}'>{icon_svg}</span>"
            f"<span class='kpi-body'>"
            f"<span class='kpi-lbl'>{e(label)}</span>"
            f"<span class='kpi-val mono tone-{tone}-text'>{value_html}</span>"
            f"<span class='kpi-sub'>{e(sub)}</span>"
            f"</span>"
            f"<span class='kpi-go'>{_ICO_CHEV_R}</span>"
            f"</button>"
        )

    kpi1_attrs = (
        f"data-select-offer='{e(held_cheaper.quote_label)}' data-inspector-tab='draft' data-open-drawer='1'"
        if held_cheaper is not None
        else "data-goto='#cmp-table'"
    )
    kpi_cards = [
        _kpi_card(_ICO_KPI_MONEY, kpi1_tone, kpi1_label, e(kpi1_val), kpi1_sub, kpi1_attrs),
    ]

    first_dup = next((d for d in decisions_sorted if d.status == QuoteStatus.DUPLICATE), None)
    kpi2_attrs = (
        f"data-select-offer='{e(first_dup.quote_label)}' data-inspector-tab='rules' data-open-drawer='1'"
        if first_dup is not None
        else "data-goto='#cmp-table'"
    )
    kpi_cards.append(
        _kpi_card(
            _ICO_KPI_DOCS,
            "ink",
            "Ofertas únicas",
            f"{result.unique_quotes_evaluated} <span class='kpi-denom'>/ {result.total_quotes_received} recibidas</span>",
            kpi2_sub,
            kpi2_attrs,
        )
    )

    kpi_cards.append(
        _kpi_card(
            _ICO_KPI_CLOCK,
            "warn",
            "Por aprobar (HITL)",
            f"<span id='kpi-pending-count'>{pending_count} {'acción' if pending_count == 1 else 'acciones'}</span>",
            kpi3_sub,
            "data-goto='#gov-queue'",
        )
    )

    if baseline is not None and baseline.usd_per_kw_cop is not None:
        kpi4_val = f"USD {es_num(baseline.usd_per_kw_cop, 2)}"
        kpi4_sub = f"por {rfq.required_power_unit} {rfq.required_power_regime} · Oferta {baseline.quote_label} · informativo"
        kpi4_attrs = f"data-select-offer='{e(baseline.quote_label)}' data-inspector-tab='rules' data-open-drawer='1'"
    else:
        kpi4_val = "—"
        kpi4_sub = "No calculable: falta potencia comparable"
        kpi4_attrs = "data-goto='#cmp-table'"
    kpi_cards.append(_kpi_card(_ICO_KPI_CHART, "ok", "Costo unitario base", e(kpi4_val), kpi4_sub, kpi4_attrs))
    kpi_cards_html = "".join(kpi_cards)

    legend_note = (
        f"* No comparable hasta aclarar {rfq.required_power_unit} {rfq.required_power_regime}"
        if has_hold_priced
        else f"Precios normalizados a {rfq.target_currency}"
    )

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Quote Evaluator — {e(rfq.rfq_id)}</title>
<meta name="description" content="Mesa auditable de evaluación de cotizaciones industriales con trazabilidad por línea, norma ISO 8528-1 y control humano (HITL).">
<link rel="icon" type="image/svg+xml" href="{_FAVICON_DATA_URI}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
 :root{{
  --ground:#F3F5F8;
  --surface:#FFFFFF;
  --surface-2:#F8F9FB;
  --surface-3:#F1F3F6;
  --line:#E3E7ED;
  --line-soft:#EDF0F4;
  --ink:#0B1220;
  --ink-2:#1F2937;
  --muted:#5B6676;
  --muted-2:#475467;
  --action:#2347D9;
  --action-hover:#1B3BB8;
  --action-soft:#EEF2FF;
  --ok:#0B6B53;
  --ok-bg:#E7F5EF;
  --hold:#3730A3;
  --hold-bg:#EEF0FF;
  --warn:#8A4B00;
  --warn-bg:#FDF1DC;
  --err:#991B1B;
  --err-bg:#FDE8E8;
  --dup:#475467;
  --dup-bg:#F1F3F6;
  --radius:8px;
  --radius-lg:14px;
  --shadow:0 1px 2px rgba(11,18,32,.04);
  --display:'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif;
  --sans:'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif;
  --mono:'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
 }}
 *{{box-sizing:border-box}}
 html{{scroll-behavior:smooth;scrollbar-width:thin;scrollbar-color:#C3CCD8 transparent}}
 ::selection{{background:#DCE6FF;color:#0B1220}}
 body{{
  margin:0;
  font-family:var(--sans);
  font-size:14px;
  line-height:1.5;
  color:var(--ink);
  background:var(--ground);
  -webkit-font-smoothing:antialiased;
  caret-color:var(--action);
 }}
 .sr-only{{
  position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;
  clip:rect(0,0,0,0);white-space:nowrap;border:0;
 }}
 .mono{{font-family:var(--mono);font-variant-numeric:tabular-nums}}
 .strong{{font-weight:600;color:var(--ink)}}
 .muted{{color:var(--muted)}}
 .nowrap{{white-space:nowrap}}
 .r{{text-align:right}}
 .c{{text-align:center}}
 .ico{{flex-shrink:0;display:inline-block;vertical-align:middle}}

 :focus-visible{{outline:2px solid var(--action);outline-offset:2px;border-radius:6px}}

 /* Header: white band, brand, segmented views, actions */
 .top-bar{{
  background:var(--surface);
  color:var(--ink);
  border-bottom:1px solid var(--line);
  position:sticky;
  top:0;
  z-index:30;
 }}
 .top-inner{{
  max-width:1440px;
  margin:0 auto;
  padding:11px 28px;
  display:flex;
  align-items:center;
  justify-content:space-between;
  gap:16px;
  flex-wrap:wrap;
 }}
 .brand-wrap{{display:flex;align-items:center;gap:10px;min-width:0}}
 .brand-mark{{width:28px;height:28px;padding:5px;border-radius:8px;background:var(--ink);color:#FFFFFF;flex-shrink:0}}
 .brand-name{{font-size:14.5px;font-weight:700;letter-spacing:-0.01em;color:var(--ink)}}
 .top-right{{display:flex;align-items:center;gap:12px;flex-wrap:wrap}}

 .chip{{
  display:inline-flex;align-items:center;gap:6px;
  height:24px;padding:0 9px;border-radius:999px;
  font-size:12px;font-weight:600;white-space:nowrap;
 }}
 .chip-demo{{height:22px;font-size:11px;background:var(--surface-3);color:var(--muted-2)}}
 .chip-outline{{height:26px;background:var(--surface);border:1px solid var(--line);color:#344054;font-weight:500}}

 .view-tabs{{display:inline-flex;background:var(--surface-3);padding:3px;border-radius:10px;gap:2px}}
 .view-tab{{
  appearance:none;border:none;background:transparent;
  color:#4A5565;font-family:var(--sans);font-size:12.5px;font-weight:500;
  height:34px;padding:0 13px;border-radius:8px;cursor:pointer;white-space:nowrap;
  transition:background .14s ease,color .14s ease;
 }}
 .view-tab:hover{{color:var(--ink)}}
 .view-tab[aria-selected="true"]{{background:var(--surface);color:var(--ink);font-weight:600;box-shadow:0 1px 2px rgba(11,18,32,.1)}}

 .hdr-actions{{display:flex;align-items:center;gap:8px}}
 .hdr-btn{{
  appearance:none;display:inline-flex;align-items:center;gap:6px;
  height:38px;padding:0 14px;border-radius:8px;
  border:1px solid #D5DAE2;background:var(--surface);color:var(--ink-2);
  font-family:var(--sans);font-size:13px;font-weight:600;cursor:pointer;white-space:nowrap;
  transition:background .12s ease,border-color .12s ease;
 }}
 .hdr-btn:hover{{background:var(--surface-2);border-color:#C3CCD8}}
 #btn-print{{background:var(--ink);border-color:var(--ink);color:#FFFFFF}}
 #btn-print:hover{{background:#1B2537}}

 /* Page shell */
 main{{max-width:1440px;margin:0 auto;padding:26px 28px 48px}}
 .view-panel{{display:none}}
 .view-panel.active{{display:block}}

 .rq-head{{margin-bottom:18px}}
 .rq-kicker{{font-size:11px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}}
 .rq-title-row{{display:flex;align-items:flex-end;justify-content:space-between;gap:16px;flex-wrap:wrap;margin-top:6px}}
 h1{{margin:0;font-family:var(--display);font-size:28px;font-weight:700;letter-spacing:-0.025em;line-height:1.15;color:var(--ink);text-wrap:balance}}
 h2{{text-wrap:balance}}
 .rq-chips{{display:flex;flex-wrap:wrap;gap:8px}}

 .card,.panel-box{{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius-lg);box-shadow:var(--shadow)}}

 /* Hero: verdict + quick comparison */
 .decision-strip{{display:grid;gap:16px;margin-bottom:20px}}
 .hero{{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);gap:28px;padding:24px 26px}}
 .verdict-box{{display:flex;flex-direction:column;gap:10px;min-width:0}}
 .verdict-kicker{{display:flex;align-items:center;gap:8px;font-size:11px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}}
 .kicker-dot{{width:8px;height:8px;border-radius:999px;background:currentColor;flex-shrink:0}}
 .verdict-offer{{font-size:14px;font-weight:500;color:var(--ink-2)}}
 .verdict-price{{font-size:34px;font-weight:600;letter-spacing:-0.03em;line-height:1.15;color:var(--ink)}}
 .verdict-chips{{display:flex;flex-wrap:wrap;gap:6px}}
 .verdict-copy{{margin:2px 0 0;font-size:13.5px;line-height:1.6;color:var(--ink-2);max-width:56ch}}
 .verdict-actions{{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-top:6px}}

 .quick-panel{{background:var(--surface-2);border-radius:12px;padding:16px 18px;display:flex;flex-direction:column;gap:12px;min-width:0}}
 .quick-head{{display:flex;align-items:center;justify-content:space-between;gap:8px}}
 .quick-title{{font-size:11px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}}
 .quick-unit{{font-size:11px;color:var(--muted)}}
 .quick-rows{{display:flex;flex-direction:column;gap:10px}}
 .quick-row{{
  appearance:none;border:none;background:transparent;padding:2px 0;margin:0;
  display:grid;grid-template-columns:26px minmax(0,1fr) minmax(60px,38%) auto;
  align-items:center;gap:10px;text-align:left;font-family:var(--sans);cursor:pointer;border-radius:6px;
 }}
 .quick-row:hover .quick-label{{color:var(--action)}}
 .quick-row[aria-pressed="true"] .quick-label{{font-weight:600}}
 .quick-badge{{display:inline-flex;align-items:center;justify-content:center;width:26px;height:26px;border-radius:999px;font-size:12px;font-weight:700}}
 .quick-label{{font-size:13px;color:var(--ink);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
 .quick-bar{{height:6px;border-radius:3px;background:#E8ECF1;overflow:hidden;display:block}}
 .quick-bar.is-empty{{background:transparent}}
 .quick-fill{{display:block;height:100%;border-radius:3px;background:#12A16B}}
 .quick-fill.tone-warn{{background:#D98A1B}}
 .quick-fill.tone-hold{{background:transparent;border:1px dashed var(--hold)}}
 .quick-fill.tone-err{{background:var(--err)}}
 .quick-fill.tone-dup{{background:var(--dup)}}
 .quick-price{{font-size:13px;font-weight:600;color:var(--ink);text-align:right}}
 .quick-note{{margin:0;font-size:12px;line-height:1.5;color:var(--muted)}}

 /* KPI cards */
 .kpi-strip{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px}}
 .kpi{{
  appearance:none;display:grid;grid-template-columns:36px minmax(0,1fr) auto;
  align-items:center;gap:12px;padding:14px 16px;text-align:left;
  font-family:var(--sans);color:var(--ink);
 }}
 button.kpi{{cursor:pointer;transition:border-color .12s ease,box-shadow .12s ease}}
 button.kpi:hover{{border-color:#C3CCD8;box-shadow:0 2px 6px rgba(11,18,32,.08)}}
 .kpi-ico{{display:inline-flex;align-items:center;justify-content:center;width:36px;height:36px;border-radius:10px}}
 .kpi-body{{display:flex;flex-direction:column;gap:1px;min-width:0}}
 .kpi-lbl{{font-size:12px;color:var(--muted)}}
 .kpi-val{{font-size:18px;font-weight:600;letter-spacing:-0.01em;color:var(--ink)}}
 .kpi-val .kpi-denom{{font-size:12.5px;font-weight:500;color:var(--muted);margin-left:4px}}
 .kpi-val .kpi-unit{{font-size:13px;font-weight:600;margin-left:3px}}
 .kpi-sub{{font-size:12px;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
 .kpi-go{{color:#98A2B3;display:inline-flex}}

 /* Tones */
 .tone-ok{{color:var(--ok);background:var(--ok-bg)}}
 .tone-hold{{color:var(--hold);background:var(--hold-bg)}}
 .tone-warn{{color:var(--warn);background:var(--warn-bg)}}
 .tone-err{{color:var(--err);background:var(--err-bg)}}
 .tone-dup{{color:var(--dup);background:var(--dup-bg)}}
 .tone-ink{{color:var(--ink);background:var(--surface-3)}}
 .tone-ok-text{{color:var(--ok)}}
 .tone-hold-text{{color:var(--hold)}}
 .tone-warn-text{{color:var(--warn)}}
 .tone-err-text{{color:var(--err)}}
 .tone-muted-text{{color:var(--muted)}}
 .tone-ink-text{{color:var(--ink)}}

 /* Workbench */
 .workbench{{display:grid;grid-template-columns:minmax(0,1.72fr) minmax(380px,1fr);gap:20px;align-items:start}}
 .left-col{{min-width:0;display:flex;flex-direction:column;gap:20px}}

 /* Comparison table card */
 .table-card{{overflow:hidden}}
 .table-head{{display:flex;align-items:flex-end;justify-content:space-between;gap:14px;flex-wrap:wrap;padding:18px 20px 14px}}
 .table-head-copy{{min-width:0}}
 .section-title{{margin:0;font-family:var(--display);font-size:16px;font-weight:700;letter-spacing:-0.01em;color:var(--ink)}}
 .section-sub{{margin:3px 0 0;font-size:12.5px;color:var(--muted)}}
 .filter-group{{display:inline-flex;flex-wrap:wrap;background:var(--surface-3);padding:3px;border-radius:10px;gap:2px}}
 .flt-btn{{
  appearance:none;border:none;background:transparent;color:#4A5565;
  font-family:var(--sans);font-size:12.5px;font-weight:500;
  height:32px;padding:0 12px;border-radius:8px;cursor:pointer;white-space:nowrap;
  transition:background .12s ease,color .12s ease;
 }}
 .flt-btn:hover{{color:var(--ink)}}
 .flt-btn[aria-pressed="true"]{{background:var(--surface);color:var(--ink);font-weight:600;box-shadow:0 1px 2px rgba(11,18,32,.1)}}

 .table-shell{{overflow-x:auto}}
 table.cmp-table{{width:100%;border-collapse:collapse;font-size:14px}}
 table.cmp-table caption{{
  position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;
  clip:rect(0,0,0,0);white-space:nowrap;border:0;
 }}
 table.cmp-table thead th{{
  background:var(--surface-2);color:var(--muted);
  font-size:11px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;
  text-align:left;white-space:nowrap;padding:10px 16px;border-bottom:1px solid var(--line);
 }}
 table.cmp-table thead th.r{{text-align:right}}
 table.cmp-table thead th.c{{text-align:center}}
 .th-key{{display:block;font-family:var(--mono);font-size:10.5px;font-weight:600;letter-spacing:.08em;margin-top:1px;text-transform:none}}
 .sort-btn{{
  appearance:none;background:none;border:none;padding:0;font:inherit;color:inherit;
  cursor:pointer;display:inline-flex;align-items:center;gap:4px;
 }}
 .sort-btn:hover{{color:var(--action)}}
 .sort-btn[data-active="true"]{{color:var(--ink)}}
 .sort-ico path{{opacity:.38;transition:opacity .12s ease}}
 th[aria-sort="ascending"] .sort-ico .sort-up,
 th[aria-sort="descending"] .sort-ico .sort-dn{{opacity:1;color:var(--action)}}
 table.cmp-table tbody td{{padding:12px 14px;border-bottom:1px solid var(--line-soft);vertical-align:top}}
 table.cmp-table tbody tr:last-child td{{border-bottom:none}}
 .cmp-row{{cursor:pointer;transition:background .12s ease}}
 .cmp-row:hover{{background:var(--surface-2)}}
 .cmp-row.selected{{background:#F4F7FF}}
 .cmp-row.selected td:first-child{{box-shadow:inset 3px 0 0 var(--action)}}
 .cmp-row.selected .offer-btn{{color:var(--action)}}
 .cmp-row.is-dup .offer-btn,.cmp-row.is-dup .strong{{color:var(--muted)}}
 .cmp-row.is-dup.selected{{background:#F4F7FF}}

 .col-offer{{padding-left:20px !important}}
 .offer-cell{{display:flex;align-items:flex-start;gap:10px}}
 .rank-plate{{
  display:inline-flex;align-items:center;justify-content:center;
  min-width:24px;height:24px;padding:0 6px;border-radius:7px;
  font-family:var(--mono);font-size:12px;font-weight:700;
  background:var(--ink);color:#FFFFFF;flex-shrink:0;
 }}
 .rank-plate.rank-1{{background:var(--ink)}}
 .rank-dash{{display:inline-flex;align-items:center;justify-content:center;min-width:24px;height:24px;border-radius:7px;background:var(--surface-3);color:var(--muted);font-family:var(--mono);font-size:12px;flex-shrink:0}}
 .offer-id{{min-width:0}}
 .offer-btn{{
  appearance:none;background:none;border:none;padding:0;margin:0;
  text-align:left;font-family:var(--sans);font-size:14px;font-weight:600;
  color:var(--ink);cursor:pointer;line-height:1.3;white-space:nowrap;
 }}
 .offer-btn:hover{{color:var(--action);text-decoration:underline;text-underline-offset:3px}}
 .cell-sub{{font-size:12px;color:var(--muted);margin-top:2px;line-height:1.4}}

 .st-tag{{
  display:inline-flex;align-items:center;gap:6px;
  height:24px;padding:0 9px;border-radius:999px;
  font-size:12px;font-weight:600;white-space:nowrap;
 }}
 .rule-strip{{display:inline-flex;align-items:center;gap:4px}}
 .rule-dot{{display:inline-flex;align-items:center;justify-content:center;width:22px;height:22px;padding:3px;border-radius:999px}}
 .empty-row td{{padding:26px 16px;text-align:center;color:var(--muted)}}
 .table-legend{{
  display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;
  padding:12px 20px;border-top:1px solid var(--line-soft);font-size:12px;color:var(--muted);
 }}
 .legend-items{{display:flex;flex-wrap:wrap;gap:14px}}
 .legend-item b{{font-family:var(--mono);font-weight:600;color:var(--ink-2);margin-right:4px}}

 /* Mobile rows */
 .mobile-cards{{display:none;flex-direction:column;padding:0 16px 8px}}
 .m-card{{padding:16px 0;display:flex;flex-direction:column;gap:12px;border-bottom:1px solid var(--line-soft)}}
 .m-card:last-child{{border-bottom:none}}
 .m-card.selected{{background:#F4F7FF;border-radius:12px;padding:16px 12px;margin:0 -12px;border-bottom-color:transparent}}
 .m-card.is-dup .m-title,.m-card.is-dup .strong{{color:var(--muted)}}
 .m-card-top{{display:flex;align-items:flex-start;justify-content:space-between;gap:8px;flex-wrap:wrap}}
 .m-card-id{{display:flex;align-items:flex-start;gap:10px}}
 .m-title{{font-weight:600;font-size:14px;color:var(--ink)}}
 .m-metrics{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}}
 .m-metrics>div{{display:flex;flex-direction:column;gap:2px}}
 .m-lbl{{font-size:11px;font-weight:600;color:var(--muted);text-transform:uppercase;letter-spacing:.06em}}
 .m-card-foot{{display:flex;align-items:center;justify-content:space-between;gap:10px}}
 .m-inspect-btn{{
  appearance:none;border:none;background:var(--action);color:#FFFFFF;
  font-family:var(--sans);font-size:13px;font-weight:600;
  padding:10px 16px;border-radius:8px;cursor:pointer;min-height:44px;
  display:inline-flex;align-items:center;gap:6px;
 }}
 .m-inspect-btn:hover{{background:var(--action-hover)}}

 /* Governance queue */
 .gov-box{{padding:4px 20px 8px}}
 .gov-head{{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;padding:14px 0 10px}}
 .gov-head h2{{margin:0;font-family:var(--display);font-size:16px;font-weight:700;letter-spacing:-0.01em;color:var(--ink)}}
 .gov-meta{{margin:3px 0 0;font-size:12.5px;color:var(--muted)}}
 .gov-progress{{display:flex;align-items:center;gap:10px}}
 .gov-bar{{width:120px;height:6px;border-radius:3px;background:#E8ECF1;overflow:hidden;display:block}}
 .gov-bar-fill{{display:block;height:100%;width:0;background:#12A16B;border-radius:3px;transition:width .2s ease}}
 .gov-row{{display:grid;grid-template-columns:auto 1fr auto;align-items:center;gap:14px;padding:16px 0;border-top:1px solid var(--line-soft)}}
 .gov-row.is-done .gov-text{{text-decoration:line-through;color:var(--muted)}}
 .gov-check{{display:inline-flex;align-items:center;gap:8px;cursor:pointer;white-space:nowrap}}
 .gov-cb{{width:16px;height:16px;accent-color:var(--action);cursor:pointer}}
 .gov-code{{font-size:12px;font-weight:600;color:var(--ink)}}
 .gov-main{{min-width:0;font-size:13.5px;color:var(--ink-2);line-height:1.5}}
 .gov-role-line{{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:6px}}
 .gov-role{{display:inline-block;font-size:11.5px;font-weight:600;color:var(--muted-2);background:var(--surface-3);padding:2px 9px;border-radius:999px}}
 .link-btn{{
  appearance:none;background:none;border:none;padding:4px 0;
  font-family:var(--sans);font-size:12.5px;font-weight:600;
  color:var(--action);cursor:pointer;white-space:nowrap;
  display:inline-flex;align-items:center;gap:5px;
 }}
 .link-btn:hover{{text-decoration:underline;text-underline-offset:3px}}
 .gov-cta{{
  appearance:none;border:1px solid #D5DAE2;background:var(--surface);color:var(--ink-2);
  height:36px;padding:0 13px;border-radius:8px;font-family:var(--sans);font-size:12.5px;font-weight:600;
  cursor:pointer;white-space:nowrap;display:inline-flex;align-items:center;gap:6px;
 }}
 .gov-cta:hover{{background:var(--surface-2);border-color:#C3CCD8}}

 /* Method cards */
 .method-grid{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}}
 .method-card{{padding:16px 18px;display:flex;flex-direction:column;gap:6px}}
 .method-head{{display:flex;align-items:center;gap:10px}}
 .method-ico{{display:inline-flex;align-items:center;justify-content:center;width:30px;height:30px;border-radius:9px;background:var(--action-soft);color:var(--action);flex-shrink:0}}
 .method-card h3{{margin:2px 0 0;font-size:13.5px;font-weight:700;color:var(--ink)}}
 .method-card p{{margin:0;font-size:12.5px;line-height:1.55;color:var(--muted)}}

 /* Evidence inspector */
 .inspector{{position:sticky;top:84px;display:flex;flex-direction:column;overflow:hidden}}
 .insp-head{{padding:18px 20px 0;display:flex;flex-direction:column;gap:8px}}
 .insp-back{{
  display:none;appearance:none;background:none;border:none;padding:4px 0;
  font-family:var(--sans);font-size:13px;font-weight:600;color:var(--action);cursor:pointer;align-self:flex-start;
 }}
 .insp-kicker{{font-size:11px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}}
 .insp-title-row{{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}}
 .insp-title-row h2{{margin:0;font-family:var(--display);font-size:18px;font-weight:700;letter-spacing:-0.015em;color:var(--ink)}}
 .insp-meta-row{{
  display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;
  background:var(--surface-2);border-radius:10px;padding:8px 10px;font-size:12px;color:var(--muted);
 }}
 .insp-tabs{{display:flex;gap:18px;padding:8px 20px 0;margin-top:10px;border-bottom:1px solid var(--line)}}
 .insp-tab{{
  appearance:none;background:none;border:none;border-bottom:2px solid transparent;margin-bottom:-1px;
  padding:10px 2px;font-family:var(--sans);font-size:13px;font-weight:600;color:var(--muted);
  cursor:pointer;white-space:nowrap;transition:color .12s ease,border-color .12s ease;
 }}
 .insp-tab:hover{{color:var(--ink)}}
 .insp-tab[aria-selected="true"]{{color:var(--ink);border-bottom-color:var(--action)}}
 .insp-body{{padding:18px 20px 22px;display:flex;flex-direction:column;gap:18px}}
 .insp-subpanel{{display:none;flex-direction:column;gap:18px}}
 .insp-subpanel.active{{display:flex}}
 .insp-section-hd{{margin:0 0 10px;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.08em;color:var(--muted)}}
 .rationale-box{{margin:0;font-size:14px;line-height:1.6;color:var(--ink);max-width:62ch}}
 .context-callout{{padding:13px 15px;border-radius:10px;font-size:12.5px;line-height:1.55;background:var(--surface-2);color:var(--ink-2);max-width:62ch}}
 .rule-list{{margin:0;padding:0;list-style:none;border-top:1px solid var(--line-soft)}}
 .rule-item{{display:grid;grid-template-columns:22px 1fr;gap:12px;align-items:start;padding:13px 0;border-bottom:1px solid var(--line-soft)}}
 .rule-item-head{{display:flex;align-items:center;gap:7px;flex-wrap:wrap;font-size:12.5px}}
 .rule-code{{font-family:var(--mono);font-size:12px;font-weight:600;color:var(--ink)}}
 .rule-detail{{margin-top:4px;font-size:12.5px;line-height:1.55;color:var(--ink-2);max-width:60ch}}

 .cite-list{{margin:0;padding:0;list-style:none;display:grid;gap:10px}}
 .cite-item{{display:flex;align-items:baseline;gap:8px;flex-wrap:wrap;font-size:12.5px}}
 .cite-field{{font-weight:600;color:var(--ink)}}
 .cite-btn{{
  appearance:none;border:none;background:var(--action-soft);color:var(--action);
  font-family:var(--mono);font-size:12px;font-weight:600;
  height:26px;padding:0 10px;border-radius:8px;cursor:pointer;
  display:inline-flex;align-items:center;gap:5px;transition:background .12s ease,color .12s ease;
 }}
 .cite-btn:hover{{background:var(--action);color:#FFFFFF}}
 .cite-excerpt{{color:var(--muted)}}

 .src-box{{border:1px solid var(--line);border-radius:10px;overflow:hidden;font-family:var(--mono);font-size:12.5px;background:var(--surface)}}
 .src-line{{display:grid;grid-template-columns:48px 1fr;padding:4px 12px;transition:background .15s ease}}
 .src-line.cited{{background:var(--ok-bg)}}
 .src-line.focused{{background:var(--warn-bg);box-shadow:inset 3px 0 0 #D98A1B}}
 .ln{{color:var(--muted);user-select:none;display:inline-flex;align-items:center;justify-content:flex-end;gap:5px;padding-right:12px;font-variant-numeric:tabular-nums}}
 .src-line.cited .ln{{color:var(--ok);font-weight:600}}
 .src-line.focused .ln{{color:#1E293B;font-weight:700}}
 .ln-dot{{width:6px;height:6px;border-radius:999px;background:currentColor;display:inline-block;flex-shrink:0}}
 .lc{{white-space:pre-wrap;overflow-wrap:anywhere;color:var(--ink)}}

 .hitl-notice{{padding:13px 15px;border-radius:10px;background:var(--warn-bg);color:var(--warn);font-size:12.5px;line-height:1.5}}
 .draft-fields{{display:grid;grid-template-columns:1fr 1fr;gap:12px}}
 .draft-fields .full{{grid-column:1 / -1}}
 .field-lbl{{display:block;font-size:12px;font-weight:600;color:var(--ink-2);margin-bottom:5px}}
 .field-input{{width:100%;height:38px;padding:0 12px;border:1px solid var(--line);border-radius:8px;font-family:var(--sans);font-size:13px;color:var(--ink);background:var(--surface)}}
 .field-input:focus{{border-color:var(--action)}}
 .draft-guard{{padding:11px 13px;border-radius:8px;font-size:12px;background:#FFF7ED;color:#9A3412}}
 .mail-subj{{font-size:13px;font-weight:600;color:var(--ink);padding:11px 13px;background:var(--surface-2);border-radius:8px}}
 .mail-body{{margin:0;padding:15px 17px;border-radius:8px;background:var(--surface-2);font-family:var(--sans);font-size:13px;line-height:1.62;white-space:pre-wrap;color:var(--ink);max-width:66ch}}
 .btn-row{{display:flex;gap:8px;flex-wrap:wrap}}
 .btn{{
  appearance:none;display:inline-flex;align-items:center;gap:8px;
  height:38px;padding:0 14px;border-radius:8px;border:1px solid #D5DAE2;background:var(--surface);color:var(--ink-2);
  font-family:var(--sans);font-size:13px;font-weight:600;cursor:pointer;white-space:nowrap;
  transition:background .12s ease,border-color .12s ease;
 }}
 .btn:hover{{background:var(--surface-2);border-color:#C3CCD8}}
 .btn.primary{{background:var(--action);border-color:var(--action);color:#FFFFFF}}
 .btn.primary:hover{{background:var(--action-hover)}}
 .mini-btn{{
  appearance:none;border:1px solid var(--line);background:var(--surface);color:var(--ink-2);
  height:28px;padding:0 10px;border-radius:8px;font-family:var(--mono);font-size:11.5px;
  display:inline-flex;align-items:center;gap:5px;cursor:pointer;
 }}
 .mini-btn:hover{{border-color:var(--action);color:var(--action)}}

 .view-head{{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-bottom:18px}}
 .view-head h2{{margin:0;font-family:var(--display);font-size:20px;font-weight:700;letter-spacing:-0.015em;color:var(--ink)}}
 .search-input{{height:38px;padding:0 14px;border:1px solid var(--line);border-radius:8px;font-family:var(--sans);font-size:13px;min-width:240px;background:var(--surface);color:var(--ink)}}
 .src-grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;align-items:stretch}}
 .src-card{{display:flex;flex-direction:column;overflow:hidden}}
 .src-head{{padding:14px 16px 8px;display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap}}
 .src-head-main{{display:flex;align-items:center;gap:10px;flex-wrap:wrap}}
 .src-head-actions{{display:flex;align-items:center;gap:8px;flex-wrap:wrap}}
 .file-title{{margin:0;font-family:var(--mono);font-size:13px;font-weight:600;color:var(--ink)}}
 .src-body{{padding:6px 0 12px;flex:1;font-family:var(--mono);font-size:12.5px}}

 .json-panel{{padding:18px 20px}}
 .json-pre{{
  margin:16px 0 0;padding:18px;border-radius:10px;
  background:#0B1220;color:#E3E7ED;color-scheme:dark;
  scrollbar-width:thin;scrollbar-color:#475467 #0B1220;
  font-family:var(--mono);font-size:12.5px;line-height:1.6;
  max-height:640px;overflow:auto;
 }}
 .warn-panel{{padding:16px 18px;background:var(--warn-bg);border-color:#F3D9A8;color:var(--warn)}}
 .warn-panel h3{{margin:0 0 6px;font-size:14px}}
 .empty-box{{padding:22px 20px;color:var(--muted)}}

 footer{{
  max-width:1440px;margin:0 auto;padding:18px 28px 32px;
  display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;
  font-size:12px;color:var(--muted);
 }}
 footer a{{color:var(--ink-2);text-decoration:underline;text-underline-offset:2px;font-weight:600}}
 footer a:hover{{color:var(--action)}}

 .print-only{{display:none}}

 /* Tablet & Mobile */
 @media (max-width:1120px){{
  .hero{{grid-template-columns:1fr}}
  .kpi-strip{{grid-template-columns:repeat(2,minmax(0,1fr))}}
  .workbench{{grid-template-columns:1fr}}
  .method-grid{{grid-template-columns:1fr}}
  .inspector{{position:fixed;inset:0;top:0;z-index:50;border-radius:0;border:none;overflow-y:auto;display:none}}
  .inspector.drawer-open{{display:flex}}
  .insp-back{{display:inline-flex;align-items:center;gap:6px}}
 }}
 @media (max-width:768px){{
  .top-bar{{position:static}}
  .top-inner{{padding:10px 16px;gap:10px}}
  main{{padding:18px 16px 36px}}
  h1{{font-size:22px}}
  .top-right{{width:100%;gap:10px}}
  .view-tabs{{width:100%;display:grid;grid-template-columns:repeat(3,minmax(0,1fr))}}
  .view-tab{{justify-content:center;padding:0 4px}}
  .hdr-actions{{width:100%;display:grid;grid-template-columns:1fr 1fr}}
  .hdr-btn{{justify-content:center}}
  .hero{{padding:18px 16px;gap:18px}}
  .verdict-price{{font-size:28px}}
  .quick-row{{grid-template-columns:26px minmax(0,1fr) auto}}
  .quick-bar{{display:none}}
  .kpi-strip{{grid-template-columns:1fr}}
  .table-shell{{display:none}}
  .mobile-cards{{display:flex}}
  .gov-row{{grid-template-columns:1fr;gap:8px;align-items:start}}
  .gov-cta{{justify-self:start}}
  .src-grid{{grid-template-columns:1fr}}
  .draft-fields{{grid-template-columns:1fr}}
  .json-pre{{white-space:pre-wrap;overflow-wrap:anywhere}}
  footer{{padding:16px 16px 28px}}
 }}
 @media (pointer:coarse){{
  .hdr-btn,.flt-btn,.btn,.cite-btn,.link-btn,.mini-btn,.insp-tab,.view-tab{{min-height:44px;display:inline-flex;align-items:center}}
 }}
 @media (prefers-reduced-motion:reduce){{
  html{{scroll-behavior:auto}}
  *{{transition:none !important;animation:none !important}}
 }}
 @media print{{
  body{{background:#FFFFFF;color:#000000;font-size:11pt}}
  main{{padding:0}}
  .top-bar{{position:static;background:#FFFFFF;color:#000000;border-bottom:2px solid #000000}}
  h1{{color:#000000}}
  .view-tabs,.hdr-actions,.filter-group,.gov-cta,.inspector,.mobile-cards,.btn-row,.search-input,.quick-panel{{display:none !important}}
  .table-shell{{display:block !important;overflow:visible}}
  .decision-strip,.workbench,.hero{{display:block}}
  .card,.panel-box,.kpi{{box-shadow:none;border-color:#94A3B8;break-inside:avoid;margin-bottom:12px}}
  .kpi-strip{{grid-template-columns:repeat(3,1fr);margin-top:10px}}
  .print-only{{display:block;margin-top:18px}}
  .print-offer{{border-top:1px solid #94A3B8;padding:10px 0;break-inside:avoid}}
 }}
</style>
</head>
<body>
<div id="live-status" class="sr-only" role="status" aria-live="polite"></div>

<header class="top-bar">
 <div class="top-inner">
  <div class="brand-wrap">
   <svg class="brand-mark" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 2L4 14h7l-1 8 9-12h-7l1-8z"/></svg>
   <div class="brand-name">Quote Evaluator</div>
   {"<span class='chip chip-demo'>Caso ficticio</span>" if is_demo else ""}
  </div>

  <div class="top-right">
   <nav class="view-tabs" role="tablist" aria-label="Vistas del reporte">
    <button type="button" class="view-tab" role="tab" id="vtab-mesa" aria-selected="true" aria-controls="view-mesa" tabindex="0" data-view="mesa">Evaluación</button>
    {sources_view_btn}
    <button type="button" class="view-tab" role="tab" id="vtab-json" aria-selected="false" aria-controls="view-json" tabindex="-1" data-view="json">Audit JSON</button>
   </nav>
   <div class="hdr-actions">
    <button type="button" class="hdr-btn" id="btn-export-csv" data-label="Exportar CSV">
     <svg class="ico" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12M7 10l5 5 5-5M5 21h14"/></svg>
     <span>Exportar CSV</span>
    </button>
    <button type="button" class="hdr-btn" id="btn-print">
     <svg class="ico" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9V3h12v6M6 18H4v-7h16v7h-2M8 14h8v7H8z"/></svg>
     <span>Imprimir dossier</span>
    </button>
   </div>
  </div>
 </div>
</header>

<main>
 <section id="view-mesa" class="view-panel active" role="tabpanel" aria-labelledby="vtab-mesa">
  <div class="rq-head">
   <div class="rq-kicker mono">SOLICITUD · {e(rfq.rfq_id)}</div>
   <div class="rq-title-row">
    <h1>{e(rfq.title)}</h1>
    <div class="rq-chips">
     <span class="chip chip-outline mono">≥ {e(es_num(rfq.required_power_value))} {e(rfq.required_power_unit)} {e(rfq.required_power_regime)}</span>
     <span class="chip chip-outline mono">{e(fx_label)}</span>
     <span class="chip chip-outline mono">{e(formatted_utc)}</span>
     <span class="chip chip-outline mono">Reglas v{e(result.rules_version)}</span>
    </div>
   </div>
  </div>

  <section class="decision-strip" aria-label="Veredicto preliminar y cifras clave">
   <div class="card hero">
    <div class="verdict-box">
     <div class="verdict-kicker tone-{verdict_kicker_tone}-text"><span class="kicker-dot"></span>{e(verdict_kicker)}</div>
     <div>
      <div class="verdict-offer">{e(hero_offer_line)}</div>
      <div class="verdict-price mono">{e(hero_price)}</div>
     </div>
     <div class="verdict-chips">{hero_chips_html}</div>
     <p class="verdict-copy">{e(hero_copy)}</p>
     <div class="verdict-actions">
      {f"<button type='button' class='btn primary' data-select-offer='{e(baseline.quote_label)}' data-inspector-tab='rules' data-open-drawer='1'><span>Auditar respaldo de {e(baseline.quote_label)}</span>{_ICO_ARROW_R}</button>" if baseline else ""}
      {f"<button type='button' class='btn' data-select-offer='{e(held_cheaper.quote_label)}' data-inspector-tab='draft' data-open-drawer='1'><span>Revisar consulta a {e(held_cheaper.quote_label)}</span></button>" if held_cheaper and held_cheaper.quote_label in draft_by_label else ""}
     </div>
    </div>

    <div class="quick-panel">
     <div class="quick-head">
      <div class="quick-title">Comparación rápida</div>
      <div class="quick-unit mono">{e(rfq.target_currency)} normalizado</div>
     </div>
     <div class="quick-rows">{''.join(quick_rows)}</div>
     {quick_note_html}
    </div>
   </div>

   <div class="kpi-strip">
    {kpi_cards_html}
   </div>
  </section>

  <div class="workbench">
   <div class="left-col">
    <section class="card table-card" aria-label="Cuadro comparativo de ofertas">
     <div class="table-head">
      <div class="table-head-copy">
       <h2 class="section-title">Cuadro comparativo</h2>
       <p class="section-sub">Ordenadas por prioridad: completas → menor precio → menor plazo. Haz clic en una fila para auditarla.</p>
      </div>
      <div class="filter-group" role="group" aria-label="Filtrar cotizaciones por estado">
       <button type="button" class="flt-btn" data-filter="ALL" aria-pressed="true">Todas <span class="mono">{bucket_counts['ALL']}</span></button>
       <button type="button" class="flt-btn" data-filter="ELIGIBLE" aria-pressed="false">Elegibles <span class="mono">{bucket_counts['ELIGIBLE']}</span></button>
       <button type="button" class="flt-btn" data-filter="ACTION" aria-pressed="false">Requieren acción <span class="mono">{bucket_counts['ACTION']}</span></button>
       <button type="button" class="flt-btn" data-filter="EXCLUDED" aria-pressed="false">Excluidas <span class="mono">{bucket_counts['EXCLUDED']}</span></button>
      </div>
     </div>

     <div class="table-shell">
      <table class="cmp-table" id="cmp-table">
       <caption>Ofertas ordenadas por prioridad de decisión. Selecciona cualquier fila para inspeccionar reglas, citas literales y borrador HITL en el panel derecho.</caption>
       <thead>
        <tr>
         <th scope="col" aria-sort="ascending"><button type="button" class="sort-btn" data-sort="priority" data-active="true"><span>Oferta</span>{_ICO_SORT}</button></th>
         <th scope="col">Estado</th>
         <th scope="col">Potencia</th>
         <th scope="col" class="r" aria-sort="none"><button type="button" class="sort-btn" data-sort="price"><span>Precio USD</span>{_ICO_SORT}</button></th>
         <th scope="col" class="r" aria-sort="none"><button type="button" class="sort-btn" data-sort="delivery"><span>Delta · Plazo</span>{_ICO_SORT}</button></th>
         <th scope="col" class="c" title="Duplicados · Completitud · Moneda · Potencia">Reglas<span class="th-key">D·C·M·P</span></th>
        </tr>
       </thead>
       <tbody id="compare-tbody">
        {''.join(table_rows)}
        <tr id="empty-filter-row" class="empty-row" hidden>
         <td colspan="6">Ninguna oferta coincide con este filtro. <button type="button" class="link-btn" id="reset-filter-btn">Ver todas las ofertas</button></td>
        </tr>
       </tbody>
      </table>
     </div>

     <div class="mobile-cards" id="mobile-cards">
      {''.join(mobile_cards)}
      <div id="mobile-empty" class="empty-box" hidden>
       Ninguna oferta coincide con este filtro. <button type="button" class="link-btn" id="mobile-reset-btn">Ver todas las ofertas</button>
      </div>
     </div>

     <div class="table-legend">
      <div class="legend-items">
       <span class="legend-item"><b>D</b> Duplicados</span>
       <span class="legend-item"><b>C</b> Completitud</span>
       <span class="legend-item"><b>M</b> Moneda</span>
       <span class="legend-item"><b>P</b> Potencia ISO 8528-1</span>
      </div>
      <span>{e(legend_note)}</span>
     </div>
    </section>

    <section class="card gov-box" id="gov-queue" aria-label="Cola de aprobación humana">
     <div class="gov-head">
      <div>
       <h2>Cola de aprobación humana</h2>
       <p class="gov-meta">Envío automático deshabilitado · cada acción la confirma una persona</p>
      </div>
      <div class="gov-progress">
       <span class="gov-bar"><span class="gov-bar-fill" id="gov-progress-fill"></span></span>
       <span class="chip tone-warn" id="gov-progress-label">{pending_count} {'pendiente' if pending_count == 1 else 'pendientes'}</span>
      </div>
     </div>
     <div id="gov-list">{gov_html}</div>
    </section>

    <section class="method-grid" aria-label="Criterios normativos y de cálculo aplicados">
     {method_cards_html}
    </section>

    {warnings_html}
   </div>

   <aside class="card inspector" id="evidence-inspector" aria-label="Inspector de evidencia">
    <div class="insp-head">
     <button type="button" class="insp-back" id="btn-close-drawer">{_ICO_ARROW_L}<span>Volver a ofertas</span></button>
     <div class="insp-kicker">Inspeccionando</div>
     <div class="insp-title-row">
      <h2 id="insp-title">{e(insp_init_title)}</h2>
      <div id="insp-badge">{insp_init_badge}</div>
     </div>
     <div class="insp-meta-row">
      <span id="insp-meta" class="mono">{e(insp_init_meta)}</span>
      <button type="button" class="mini-btn" id="btn-copy-sha" data-label="Copiar SHA-256">Copiar SHA-256</button>
     </div>
    </div>

    <div class="insp-tabs" role="tablist" aria-label="Secciones del inspector">
     <button type="button" class="insp-tab" role="tab" id="itab-rules" aria-selected="true" aria-controls="ipanel-rules" tabindex="0" data-itab="rules">Reglas y citas</button>
     <button type="button" class="insp-tab" role="tab" id="itab-source" aria-selected="false" aria-controls="ipanel-source" tabindex="-1" data-itab="source">Documento fuente</button>
     <button type="button" class="insp-tab" role="tab" id="itab-draft" aria-selected="false" aria-controls="ipanel-draft" tabindex="-1" data-itab="draft">Borrador HITL</button>
    </div>

    <div class="insp-body">
     <div id="ipanel-rules" class="insp-subpanel active" role="tabpanel" aria-labelledby="itab-rules"></div>
     <div id="ipanel-source" class="insp-subpanel" role="tabpanel" aria-labelledby="itab-source"></div>
     <div id="ipanel-draft" class="insp-subpanel" role="tabpanel" aria-labelledby="itab-draft"></div>
    </div>
   </aside>
  </div>

  <section class="print-only" aria-label="Anexo de auditoría imprimible">
   <h2>Anexo de auditoría y trazabilidad a fuente</h2>
   <div class="print-summary">{summary_html}</div>
   {''.join(print_audit_blocks)}
  </section>
 </section>

 {f'''<section id="view-fuentes" class="view-panel" role="tabpanel" aria-labelledby="vtab-fuentes">
  <div class="view-head">
   <h2>Documentos fuente evaluados</h2>
   <input type="search" id="src-search" class="search-input" placeholder="Buscar texto, moneda o archivo…" aria-label="Buscar en documentos fuente">
  </div>
  {source_docs_html}
 </section>''' if has_sources else ''}

 <section id="view-json" class="view-panel" role="tabpanel" aria-labelledby="vtab-json">
  <div class="card json-panel">
   <div class="view-head">
    <div>
     <h2>Registro de auditoría (audit_log.json)</h2>
     <p class="cell-sub">Salida inmutable · Reglas v{e(result.rules_version)} · Extractor {e(result.extractor_mode)} (llamadas LLM: {result.llm_calls_made}, caché: {result.llm_cache_hits}, costo IA: USD {e(str(result.estimated_total_llm_cost_usd))})</p>
    </div>
    <div class="btn-row">
     <input type="search" id="json-search" class="search-input" placeholder="Filtrar líneas del JSON…" aria-label="Filtrar líneas del JSON">
     <button type="button" class="btn" id="btn-copy-json" data-label="Copiar JSON">Copiar JSON</button>
     <button type="button" class="btn primary" id="btn-download-json" data-label="Descargar JSON">Descargar JSON</button>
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

function svgMark(kind) {{
  if (kind === 'check') return '<svg width="12" height="12" viewBox="0 0 12 12" fill="none" aria-hidden="true"><path d="M2.5 6.3L4.8 8.6L9.5 3.4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  if (kind === 'alert') return '<svg width="12" height="12" viewBox="0 0 12 12" fill="none" aria-hidden="true"><path d="M6 2.5V6.6" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><circle cx="6" cy="9.2" r="1" fill="currentColor"/></svg>';
  if (kind === 'pause') return '<svg width="12" height="12" viewBox="0 0 12 12" fill="none" aria-hidden="true"><path d="M4.2 3V9M7.8 3V9" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>';
  return '<svg width="12" height="12" viewBox="0 0 12 12" fill="none" aria-hidden="true"><path d="M3.2 3.2L8.8 8.8M8.8 3.2L3.2 8.8" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>';
}}

function svgIcon(kind) {{
  if (kind === 'check') return '<svg class="ico" width="13" height="13" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M3.5 8.3L6.6 11.4L12.8 4.8" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  if (kind === 'arrow-r') return '<svg class="ico" width="13" height="13" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M3.5 8H12.5M9 4.5L12.5 8L9 11.5" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  if (kind === 'arrow-l') return '<svg class="ico" width="13" height="13" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M12.5 8H3.5M7 4.5L3.5 8L7 11.5" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  return '<svg class="ico" width="12" height="12" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M5 11L11 5M6.5 5H11V9.5" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>';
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

/* WAI-ARIA Tablist Helper */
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

function openDrawerIfCompact() {{
  const insp = document.getElementById('evidence-inspector');
  if (window.matchMedia('(max-width: 1120px)').matches) {{
    insp.classList.add('drawer-open');
    document.body.style.overflow = 'hidden';
    const back = document.getElementById('btn-close-drawer');
    if (back) back.focus();
  }}
}}

function closeDrawer() {{
  const insp = document.getElementById('evidence-inspector');
  insp.classList.remove('drawer-open');
  document.body.style.overflow = '';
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
  document.getElementById('insp-badge').innerHTML = '<span class="st-tag tone-' + esc(d.tone) + '">' + esc(d.status_label) + '</span>';
  document.getElementById('insp-meta').textContent = d.source_file + ' · SHA-256 ' + d.sha256.slice(0, 16) + '…';

  const shaBtn = document.getElementById('btn-copy-sha');
  shaBtn.onclick = () => copyTextSafe(d.sha256, shaBtn, 'Hash SHA-256 completo copiado.');

  // 1. Reglas y citas
  const rulesHtml = d.rules.map(r => (
    '<li class="rule-item">' +
    '<span class="rule-dot tone-' + esc(r.tone) + '">' + svgMark(r.mark) + '</span>' +
    '<div><div class="rule-item-head"><span class="rule-code">' + esc(r.rule_id) + '</span>' +
    '<strong>' + esc(r.title) + '</strong>' +
    '<span class="st-tag tone-' + esc(r.tone) + '">' + esc(r.outcome_label) + '</span></div>' +
    '<div class="rule-detail">' + esc(r.detail) + '</div></div></li>'
  )).join('');

  const citesHtml = d.citations.map(c => {{
    const loc = c.file_name + ':L' + c.line_number;
    const locEl = (UI.has_sources && c.line_number != null)
      ? '<button type="button" class="cite-btn" data-jump-line="' + c.line_number + '"><span>' + esc(loc) + '</span>' + svgIcon('arrow-ur') + '</button>'
      : '<code class="mono">' + esc(loc) + '</code>';
    return '<li class="cite-item"><span class="cite-field">' + esc(c.label) + '</span> ' + locEl + ' <span class="cite-excerpt">«' + esc(c.raw_excerpt) + '»</span></li>';
  }}).join('') || '<li class="muted">Sin citas registradas.</li>';

  document.getElementById('ipanel-rules').innerHTML =
    '<p class="rationale-box">' + esc(d.rationale) + '</p>' +
    (d.context_note ? '<div class="context-callout">' + esc(d.context_note) + '</div>' : '') +
    '<div><h3 class="insp-section-hd">Reglas evaluadas</h3><ul class="rule-list">' + rulesHtml + '</ul></div>' +
    '<div><h3 class="insp-section-hd">Trazabilidad a fuente</h3><ul class="cite-list">' + citesHtml + '</ul></div>' +
    '<div class="btn-row">' +
    (UI.has_sources && d.focus_line ? '<button type="button" class="btn primary" id="btn-open-src-focus"><span>Ver línea clave (<span class="mono">' + esc(d.source_file) + ':L' + d.focus_line + '</span>)</span>' + svgIcon('arrow-r') + '</button>' : '') +
    (d.has_draft ? '<button type="button" class="btn" id="btn-open-draft-tab"><span>Abrir borrador HITL</span>' + svgIcon('arrow-r') + '</button>' : '') +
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
    panel.innerHTML = '<div class="context-callout">Texto fuente no adjunto para ' + esc(d.source_file) + '.</div>';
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
    const sr = isFocus ? '<span class="sr-only">Línea seleccionada: </span>' : (isCited ? '<span class="sr-only">Línea citada: </span>' : '');
    return '<div class="' + cls + '" data-ln="' + ln + '"><span class="ln">' + dot + sr + ln + '</span><span class="lc">' + esc(line || ' ') + '</span></div>';
  }}).join('');

  panel.innerHTML =
    '<div class="insp-meta-row">' +
    '<span>Líneas citadas marcadas en verde; línea activa resaltada en ámbar.</span>' +
    (STATE.prevItab ? '<button type="button" class="link-btn" id="btn-back-rules">' + svgIcon('arrow-l') + '<span>Volver a reglas</span></button>' : '') +
    '</div>' +
    '<div class="src-box">' + rows + '</div>' +
    (UI.has_sources ? '<div class="btn-row"><button type="button" class="btn" id="btn-all-sources"><span>Abrir vista completa de documentos</span>' + svgIcon('arrow-r') + '</button></div>' : '');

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
      '<div class="context-callout"><strong>Sin consulta pendiente:</strong> Oferta ' + esc(d.quote_label) +
      ' (' + esc(d.status_label) + ') no requiere borrador de aclaración al proveedor.</div>';
    return;
  }}
  const meta = getDraftMeta(d.quote_label);
  const resolvedBody = interpolateDraftBody(d.draft.body, meta);
  const hasBrackets = /\\[[^\\]]+\\]/.test(resolvedBody) || !meta.to.trim();

  panel.innerHTML =
    '<div class="hitl-notice"><strong>Control humano obligatorio (HITL):</strong> sin envío automático ni cliente SMTP. Este borrador está aislado y no expone precios ni nombres de otros proveedores.</div>' +
    '<div class="draft-fields">' +
    '<div class="full"><label class="field-lbl" for="dr-to">Destinatario (correo del proveedor)</label>' +
    '<input id="dr-to" class="field-input" type="email" placeholder="ventas@proveedor.cl" value="' + esc(meta.to) + '"></div>' +
    '<div><label class="field-lbl" for="dr-name">Nombre del responsable</label>' +
    '<input id="dr-name" class="field-input" type="text" placeholder="Ej. Camila Rojas" value="' + esc(meta.name) + '"></div>' +
    '<div><label class="field-lbl" for="dr-role">Cargo / Área</label>' +
    '<input id="dr-role" class="field-input" type="text" placeholder="Ej. Compras Técnicas" value="' + esc(meta.role) + '"></div>' +
    '</div>' +
    '<div id="dr-guard" class="draft-guard"' + (hasBrackets ? '' : ' hidden') + '>Completa el correo destinatario y los corchetes <code>[...]</code> antes de enviar desde tu cliente de correo.</div>' +
    '<div><h3 class="insp-section-hd">Asunto</h3><div class="mail-subj">' + esc(d.draft.subject) + '</div></div>' +
    '<div><h3 class="insp-section-hd">Cuerpo del borrador (' + esc(d.draft.draft_id) + ')</h3><pre class="mail-body" id="dr-preview">' + esc(resolvedBody) + '</pre></div>' +
    '<div class="btn-row">' +
    '<button type="button" class="btn" id="btn-copy-draft" data-label="Copiar cuerpo">Copiar cuerpo</button>' +
    '<button type="button" class="btn primary" id="btn-dl-eml" data-label="Descargar .eml">Descargar .eml</button>' +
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

function selectOffer(label, itab, openDrawer = false, syncHash = true) {{
  if (!DEC_MAP[label]) return;
  STATE.offer = label;
  STATE.focusLine = DEC_MAP[label].focus_line;
  STATE.prevItab = null;

  document.querySelectorAll('.cmp-row, .m-card').forEach(el => {{
    const active = el.dataset.offer === label;
    el.classList.toggle('selected', active);
    const btn = el.querySelector('.offer-btn');
    if (btn) btn.setAttribute('aria-pressed', active ? 'true' : 'false');
  }});

  document.querySelectorAll('.quick-row').forEach(el => {{
    el.setAttribute('aria-pressed', el.dataset.selectOffer === label ? 'true' : 'false');
  }});

  if (STATE.view !== 'mesa') setView('mesa', false);
  renderInspector();
  if (itab) setInspectorTab(itab, false);
  if (openDrawer) openDrawerIfCompact();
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
  document.querySelectorAll('#mobile-cards .m-card').forEach(card => {{
    const ok = bucket === 'ALL' || card.dataset.bucket === bucket;
    card.hidden = !ok;
    if (ok) mShown++;
  }});
  document.getElementById('mobile-empty').hidden = mShown > 0;
  announce(shown + ' ofertas visibles.');
}}

function sortTable(key) {{
  if (STATE.sortKey === key) STATE.sortDir *= -1;
  else {{ STATE.sortKey = key; STATE.sortDir = 1; }}
  const tbody = document.getElementById('compare-tbody');
  const emptyRow = document.getElementById('empty-filter-row');
  const rows = Array.from(tbody.querySelectorAll('.cmp-row'));
  const attr = 'sort' + key.charAt(0).toUpperCase() + key.slice(1);
  rows.sort((a, b) => (Number(a.dataset[attr]) - Number(b.dataset[attr])) * STATE.sortDir);
  rows.forEach(r => tbody.insertBefore(r, emptyRow));

  document.querySelectorAll('#cmp-table thead th').forEach(th => {{
    const btn = th.querySelector('.sort-btn');
    if (!btn) return;
    const active = btn.dataset.sort === key;
    btn.dataset.active = active ? 'true' : 'false';
    th.setAttribute('aria-sort', active ? (STATE.sortDir === 1 ? 'ascending' : 'descending') : 'none');
  }});
  announce('Tabla ordenada por ' + key + '.');
}}

/* Local Governance Checklist Persistence */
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
    if (kpi) kpi.textContent = remaining + ' ' + (remaining === 1 ? 'acción' : 'acciones');
    const lbl = document.getElementById('gov-progress-label');
    if (lbl) {{
      const remTxt = remaining + (remaining === 1 ? ' pendiente' : ' pendientes');
      const doneTxt = done ? ' · ' + done + (done === 1 ? ' revisada' : ' revisadas') : '';
      lbl.textContent = remTxt + doneTxt;
      lbl.className = 'chip ' + (remaining === 0 ? 'tone-ok' : 'tone-warn');
    }}
    const fill = document.getElementById('gov-progress-fill');
    if (fill) fill.style.width = (total ? Math.round(done / total * 100) : 0) + '%';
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

/* Event Wiring */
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
    selectOffer(tr.dataset.offer, null, true);
  }});
}});

document.querySelectorAll('[data-select-offer]').forEach(btn => {{
  btn.addEventListener('click', (ev) => {{
    ev.stopPropagation();
    selectOffer(btn.dataset.selectOffer, btn.dataset.inspectorTab || null, btn.dataset.openDrawer === '1');
  }});
}});

document.querySelectorAll('[data-jump-offer]').forEach(btn => {{
  btn.addEventListener('click', () => selectOffer(btn.dataset.jumpOffer, 'source', true));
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
    document.querySelectorAll('#src-grid .src-card').forEach(card => {{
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

document.querySelectorAll('[data-goto]').forEach(btn => {{
  btn.addEventListener('click', () => {{
    const target = document.querySelector(btn.dataset.goto);
    if (target) target.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
  }});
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
