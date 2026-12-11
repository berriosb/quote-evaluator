from __future__ import annotations

import hashlib
import json
from decimal import Decimal

from quote_evaluator.fmt import FIELD_LABELS_ES, es_num, usd
from quote_evaluator.models import (
    DecisionRecord,
    ExtractedQuote,
    GovernanceAction,
    QuoteStatus,
    RFQConfig,
    RuleCheck,
    RuleOutcome,
    SourceRef,
    SupplierDraft,
)


def compute_content_fingerprint(quote: ExtractedQuote) -> str:
    """Hash canónico de especificaciones técnico-comerciales (independiente del archivo o formato)."""
    canonical = {
        "power": (
            [str(quote.power.value.value.normalize()), quote.power.value.unit.upper(), quote.power.value.regime.upper()]
            if quote.power
            else None
        ),
        "price": (
            [str(quote.price.value.amount.normalize()), quote.price.value.currency.upper()]
            if quote.price
            else None
        ),
        "delivery_days": quote.delivery_days.value if quote.delivery_days else None,
        "warranty_months": quote.warranty_months.value if quote.warranty_months else None,
    }
    encoded = json.dumps(canonical, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _same_origin(a: ExtractedQuote, b: ExtractedQuote) -> bool:
    """Determina si dos ofertas con datos idénticos pertenecen al mismo origen (proveedor o código)."""
    if a.quote_code and b.quote_code and a.quote_code.strip().lower() == b.quote_code.strip().lower():
        return True
    return a.supplier_name.strip().lower() == b.supplier_name.strip().lower()


def _collect_citations(quote: ExtractedQuote) -> dict[str, SourceRef]:
    citations: dict[str, SourceRef] = {}
    for name in ("power", "price", "delivery_days", "warranty_months"):
        field = getattr(quote, name)
        if field is not None:
            citations[name] = field.source
    for m in quote.missing:
        if m.source is not None:
            citations[f"faltante:{m.field}"] = m.source
    return citations


def _fmt_power(quote: ExtractedQuote) -> str | None:
    if quote.power is None:
        return None
    p = quote.power.value
    return f"{es_num(p.value)} {p.unit} {p.regime}"


def evaluate_quotes(quotes: list[ExtractedQuote], rfq: RFQConfig) -> list[DecisionRecord]:
    """Aplica reglas determinísticas versionadas: duplicados, completitud, moneda, potencia y ranking."""
    ordered = sorted(quotes, key=lambda q: q.source_file)

    seen_docs: dict[str, ExtractedQuote] = {}
    seen_content: dict[str, list[ExtractedQuote]] = {}
    decisions: list[DecisionRecord] = []

    for quote in ordered:
        fingerprint = compute_content_fingerprint(quote)
        checks: list[RuleCheck] = []
        missing = [m for m in quote.missing if m.field in rfq.required_fields]
        missing_es = [FIELD_LABELS_ES.get(m.field, m.field) for m in missing]
        base = dict(
            quote_label=quote.quote_label,
            supplier_name=quote.supplier_name,
            quote_code=quote.quote_code,
            source_file=quote.source_file,
            document_sha256=quote.document_sha256,
            content_fingerprint=fingerprint,
            reported_power_display=_fmt_power(quote),
            original_price_display=(
                f"{quote.price.value.currency} {es_num(quote.price.value.amount)}"
                if quote.price
                else None
            ),
            delivery_days=quote.delivery_days.value if quote.delivery_days else None,
            warranty_months=quote.warranty_months.value if quote.warranty_months else None,
            missing=missing,
            source_citations=_collect_citations(quote),
        )

        # R-EXT-001: documento ilegible -> bloqueo inmediato sin inferir nada.
        if quote.extraction_method == "failed":
            checks.append(RuleCheck(rule_id="R-EXT-001", outcome=RuleOutcome.FAIL, detail="; ".join(quote.extraction_errors)))
            decisions.append(
                DecisionRecord(
                    **base,
                    status=QuoteStatus.BLOCKED_ERROR,
                    rule_checks=checks,
                    rationale="Documento no procesable; requiere revisión humana. No se infieren valores.",
                )
            )
            continue

        # R-DUP-001: duplicado exacto por SHA-256 o mismo contenido + mismo proveedor/código.
        dup_original: ExtractedQuote | None = seen_docs.get(quote.document_sha256)
        dup_type = "EXACT_DOCUMENT" if dup_original else None
        same_spec_different_supplier: str | None = None

        if dup_original is None and fingerprint in seen_content:
            for prev in seen_content[fingerprint]:
                if _same_origin(quote, prev):
                    dup_original = prev
                    dup_type = "SAME_CONTENT"
                    break
            if dup_original is None:
                same_spec_different_supplier = seen_content[fingerprint][0].quote_label

        if dup_original is not None:
            detail = (
                "documento idéntico byte a byte (mismo SHA-256 de archivo)"
                if dup_type == "EXACT_DOCUMENT"
                else "mismos datos técnico-comerciales y mismo origen con distinto formato"
            )
            checks.append(
                RuleCheck(
                    rule_id="R-DUP-001",
                    outcome=RuleOutcome.FAIL,
                    detail=f"Duplicado de la oferta {dup_original.quote_label}: {detail} (sha256={quote.document_sha256[:12]}).",
                )
            )
            decisions.append(
                DecisionRecord(
                    **base,
                    status=QuoteStatus.DUPLICATE,
                    duplicate_of=dup_original.quote_label,
                    duplicate_type=dup_type,
                    rule_checks=checks,
                    rationale=(
                        f"Duplicado de la oferta {dup_original.quote_label} ({detail}). "
                        "Se excluye de la comparación para no contarla dos veces; se conserva en auditoría."
                    ),
                )
            )
            continue

        seen_docs[quote.document_sha256] = quote
        seen_content.setdefault(fingerprint, []).append(quote)
        if same_spec_different_supplier:
            checks.append(
                RuleCheck(
                    rule_id="R-DUP-001",
                    outcome=RuleOutcome.WARN,
                    detail=(
                        f"Especificaciones y precio idénticos a {same_spec_different_supplier}, pero distinto proveedor/código; "
                        "no se descarta automáticamente (verificar posible reenvío)."
                    ),
                )
            )
        else:
            checks.append(
                RuleCheck(
                    rule_id="R-DUP-001",
                    outcome=RuleOutcome.PASS,
                    detail=f"Oferta única verificada (sha256={quote.document_sha256[:12]}).",
                )
            )

        # R-CMP-001: completitud de campos obligatorios (ausente vs declarado "no indicado").
        if missing:
            detail = "; ".join(f"{FIELD_LABELS_ES.get(m.field, m.field)} ({m.kind.value})" for m in missing)
            checks.append(RuleCheck(rule_id="R-CMP-001", outcome=RuleOutcome.WARN, detail=f"Faltantes detectados: {detail}."))
        else:
            checks.append(RuleCheck(rule_id="R-CMP-001", outcome=RuleOutcome.PASS, detail="Todos los campos requeridos están presentes."))

        # R-CUR-001: normalización monetaria exacta con Decimal (fail-closed si moneda sin tasa).
        price_usd = rate = None
        if quote.price is not None:
            curr = quote.price.value.currency
            if curr in rfq.exchange_rates_to_usd:
                rate = rfq.exchange_rates_to_usd[curr]
                price_usd = (quote.price.value.amount * rate).quantize(Decimal("0.01"))
                checks.append(
                    RuleCheck(
                        rule_id="R-CUR-001",
                        outcome=RuleOutcome.PASS,
                        detail=f"{curr} {es_num(quote.price.value.amount)} × {es_num(rate, 2)} = {usd(price_usd)}.",
                    )
                )
            else:
                checks.append(
                    RuleCheck(
                        rule_id="R-CUR-001",
                        outcome=RuleOutcome.FAIL,
                        detail=f"Moneda {curr!r} sin tasa declarada en la RFQ; no se asume paridad.",
                    )
                )

        if quote.price is None or quote.power is None or price_usd is None:
            reason = "moneda sin tasa declarada" if quote.price is not None and price_usd is None else "falta potencia o precio"
            decisions.append(
                DecisionRecord(
                    **base,
                    status=QuoteStatus.BLOCKED_ERROR,
                    normalized_price_usd=price_usd,
                    exchange_rate_applied=rate,
                    rule_checks=checks,
                    rationale=f"Bloqueada ({reason}); requiere revisión humana. No se infieren valores.",
                )
            )
            continue

        # R-PWR-001: potencia técnica sin equivalencias implícitas (ISO 8528-1).
        p = quote.power.value
        req = f"{es_num(rfq.required_power_value)} {rfq.required_power_unit} {rfq.required_power_regime}"
        comparable = None
        per_kw = None
        if p.unit.upper() != rfq.required_power_unit.upper() or p.regime.upper() != rfq.required_power_regime.upper():
            status = QuoteStatus.HOLD_TECHNICAL_AMBIGUITY
            reasons = []
            if p.unit.upper() != rfq.required_power_unit.upper():
                if {p.unit.upper(), rfq.required_power_unit.upper()} == {"KVA", "KW"}:
                    reasons.append(f"unidad {p.unit} ≠ {rfq.required_power_unit} (kVA→kW requiere factor de potencia no declarado)")
                else:
                    reasons.append(f"unidad {p.unit} ≠ {rfq.required_power_unit} (unidad distinta; no se aplican conversiones automáticas)")
            if p.regime.upper() != rfq.required_power_regime.upper():
                reasons.append(f"régimen {p.regime} ≠ {rfq.required_power_regime} (ISO 8528-1 define regímenes distintos; sin conversión sin datos del fabricante)")
            checks.append(RuleCheck(rule_id="R-PWR-001", outcome=RuleOutcome.HOLD, detail=f"No comparable: {'; '.join(reasons)}."))
            rationale = (
                f"Retenida: reporta {_fmt_power(quote)} y la RFQ exige ≥ {req}. No se asume factor de potencia "
                "ni equivalencia de régimen; se solicita al proveedor la potencia COP en kW."
            )
        elif p.value < rfq.required_power_value:
            status = QuoteStatus.REJECTED_UNDER_SPEC
            comparable = p.value
            checks.append(RuleCheck(rule_id="R-PWR-001", outcome=RuleOutcome.FAIL, detail=f"{es_num(p.value)} < {req}."))
            rationale = f"Rechazada: potencia {_fmt_power(quote)} inferior al mínimo {req}."
        else:
            comparable = p.value
            per_kw = (price_usd / p.value).quantize(Decimal("0.01"))
            checks.append(RuleCheck(rule_id="R-PWR-001", outcome=RuleOutcome.PASS, detail=f"{es_num(p.value)} ≥ {req}."))
            if missing:
                status = QuoteStatus.OBSERVED_MISSING_DATA
                rationale = (
                    f"Cumple potencia ({_fmt_power(quote)}); precio normalizado {usd(price_usd)}. "
                    f"Queda observada hasta completar: {', '.join(missing_es)}."
                )
            else:
                status = QuoteStatus.ELIGIBLE
                extras = [f"precio normalizado {usd(price_usd)}"]
                if quote.delivery_days is not None:
                    extras.append(f"entrega {quote.delivery_days.value} días")
                if quote.warranty_months is not None:
                    extras.append(f"garantía {quote.warranty_months.value} meses")
                rationale = f"Cumple potencia ({_fmt_power(quote)}) y está completa; {', '.join(extras)}."

        decisions.append(
            DecisionRecord(
                **base,
                status=status,
                comparable_power_kw_cop=comparable,
                normalized_price_usd=price_usd,
                usd_per_kw_cop=per_kw,
                exchange_rate_applied=rate,
                rule_checks=checks,
                rationale=rationale,
            )
        )

    # Ranking provisional: completas primero, luego observadas; menor precio total USD y menor plazo.
    rankables = [d for d in decisions if d.status in {QuoteStatus.ELIGIBLE, QuoteStatus.OBSERVED_MISSING_DATA}]
    rankables.sort(key=lambda d: (d.status != QuoteStatus.ELIGIBLE, d.normalized_price_usd, d.delivery_days or 10**6))
    for idx, dec in enumerate(rankables, start=1):
        dec.rank = idx

    return decisions


def build_pending_approvals(
    decisions: list[DecisionRecord],
    drafts: list[SupplierDraft],
) -> list[GovernanceAction]:
    """Genera la cola explícita de validaciones humanas 'por aprobar' (gobernanza HITL)."""
    actions: list[GovernanceAction] = []
    draft_by_label = {d.quote_label: d for d in drafts}

    for d in decisions:
        draft = draft_by_label.get(d.quote_label)
        draft_ref = f"del borrador {draft.draft_id}" if draft else "de consulta"
        if d.status == QuoteStatus.HOLD_TECHNICAL_AMBIGUITY:
            actions.append(
                GovernanceAction(
                    action_id=f"GOV-TEC-{d.quote_label}",
                    quote_label=d.quote_label,
                    owner_role="Ingeniería",
                    summary=(
                        f"Revisar y aprobar envío {draft_ref} a {d.supplier_name} "
                        f"para aclarar potencia en kW COP (reportó {d.reported_power_display}) y validar ficha técnica ISO 8528-1."
                    ),
                )
            )
        elif d.status == QuoteStatus.OBSERVED_MISSING_DATA:
            missing_es = ", ".join(FIELD_LABELS_ES.get(f, f) for f in d.missing_fields)
            actions.append(
                GovernanceAction(
                    action_id=f"GOV-COM-{d.quote_label}",
                    quote_label=d.quote_label,
                    owner_role="Compras",
                    summary=(
                        f"Revisar y aprobar envío {draft_ref} a {d.supplier_name} "
                        f"para confirmar dato faltante ({missing_es}) antes de habilitarla para adjudicación."
                    ),
                )
            )
        elif d.status == QuoteStatus.BLOCKED_ERROR:
            actions.append(
                GovernanceAction(
                    action_id=f"GOV-ERR-{d.quote_label}",
                    quote_label=d.quote_label,
                    owner_role="Ingeniería y Compras",
                    summary=f"Revisar manualmente la oferta bloqueada {d.quote_label} ({d.source_file}): {d.rationale}",
                )
            )

    if any(d.status == QuoteStatus.ELIGIBLE for d in decisions):
        top = next(d for d in sorted(decisions, key=lambda x: x.rank or 999) if d.status == QuoteStatus.ELIGIBLE)
        days_part = f", {top.delivery_days} días" if top.delivery_days is not None else ""
        actions.append(
            GovernanceAction(
                action_id=f"GOV-DEC-{top.quote_label}",
                quote_label=top.quote_label,
                owner_role="Ingeniería y Compras",
                summary=(
                    f"Decidir si adjudicar a la oferta {top.quote_label} ({usd(top.normalized_price_usd)}{days_part}) "
                    "o esperar la aclaración técnica de las ofertas retenidas/observadas."
                ),
            )
        )
    return actions


def build_recommendation(decisions: list[DecisionRecord]) -> str:
    """Resumen ejecutivo determinístico para ingeniería/compras (no adjudica automáticamente)."""
    ranked = sorted((d for d in decisions if d.rank), key=lambda d: d.rank)
    held = [d for d in decisions if d.status == QuoteStatus.HOLD_TECHNICAL_AMBIGUITY]
    dups = [d for d in decisions if d.status == QuoteStatus.DUPLICATE]
    blocked = [d for d in decisions if d.status == QuoteStatus.BLOCKED_ERROR]

    def days(d: DecisionRecord) -> str:
        return f"{d.delivery_days} días" if d.delivery_days is not None else "plazo no informado"

    def missing(d: DecisionRecord) -> str:
        return ", ".join(FIELD_LABELS_ES.get(f, f) for f in d.missing_fields)

    parts: list[str] = []
    eligible = [d for d in ranked if d.status == QuoteStatus.ELIGIBLE]
    if eligible:
        top = eligible[0]
        warr = f", garantía de {top.warranty_months} meses" if top.warranty_months is not None else ""
        parts.append(
            f"La oferta {top.quote_label} es la mejor opción completa y verificable hoy "
            f"({usd(top.normalized_price_usd)}, {days(top)}{warr})."
        )
    else:
        parts.append("Ninguna oferta está completa y verificable hoy; no se recomienda adjudicar todavía.")
    for d in ranked:
        if d.status == QuoteStatus.OBSERVED_MISSING_DATA:
            parts.append(
                f"La oferta {d.quote_label} cumple la potencia ({usd(d.normalized_price_usd)}, {days(d)}), "
                f"pero falta confirmar: {missing(d)}."
            )
    for d in held:
        parts.append(
            f"La oferta {d.quote_label} ({d.reported_power_display}, {usd(d.normalized_price_usd)}, {days(d)}) "
            "no es comparable hasta que el proveedor confirme la potencia en kW COP; si cumple el "
            "requisito, podría cambiar el ranking."
        )
    for d in dups:
        parts.append(f"La oferta {d.quote_label} se excluyó por ser duplicado de {d.duplicate_of}.")
    for d in blocked:
        parts.append(f"La oferta {d.quote_label} quedó bloqueada para revisión humana.")
    parts.append("La adjudicación final la decide una persona: este sistema no envía correos ni adjudica.")
    return " ".join(parts)
