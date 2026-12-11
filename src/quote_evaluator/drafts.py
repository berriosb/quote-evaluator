from __future__ import annotations

from quote_evaluator.fmt import FIELD_LABELS_ES, es_num
from quote_evaluator.models import DecisionRecord, MissingKind, QuoteStatus, RFQConfig, SupplierDraft


def _clarifications_for(dec: DecisionRecord, rfq: RFQConfig) -> list[str]:
    items: list[str] = []

    if dec.status == QuoteStatus.HOLD_TECHNICAL_AMBIGUITY:
        items.append(
            f"Su oferta indica {dec.reported_power_display}. Para compararla con el requisito "
            f"(al menos {es_num(rfq.required_power_value)} {rfq.required_power_unit} en régimen "
            f"{rfq.required_power_regime}, según ISO 8528-1), ¿podrían indicar la potencia continua (COP) "
            "en kW del equipo ofertado, el factor de potencia nominal del alternador y adjuntar la ficha "
            "técnica del fabricante con sus regímenes de potencia?"
        )

    for m in dec.missing:
        if m.field == "warranty_months":
            if m.kind == MissingKind.DECLARED_NOT_INDICATED:
                items.append(
                    "La cotización señala la garantía como \"no indicada\". ¿Podrían confirmar su plazo "
                    "(en meses y/u horas de operación) y su cobertura?"
                )
            else:
                items.append(
                    "La cotización no incluye información de garantía. ¿Podrían indicar su plazo "
                    "(en meses y/u horas de operación) y su cobertura?"
                )
        elif m.field == "power" and dec.status == QuoteStatus.HOLD_TECHNICAL_AMBIGUITY:
            continue
        else:
            label = FIELD_LABELS_ES.get(m.field, m.field)
            items.append(f"¿Podrían confirmar el dato de {label}? No logramos identificarlo en la cotización.")

    return items


def build_supplier_drafts(decisions: list[DecisionRecord], rfq: RFQConfig) -> list[SupplierDraft]:
    """Genera un borrador por proveedor con solo SUS observaciones. Nunca se envían."""
    if rfq.send_emails_enabled:
        raise PermissionError(
            "Política de seguridad: este flujo solo genera borradores; el envío automático está prohibido."
        )

    drafts: list[SupplierDraft] = []
    for dec in decisions:
        if dec.status in {QuoteStatus.DUPLICATE, QuoteStatus.BLOCKED_ERROR, QuoteStatus.REJECTED_UNDER_SPEC}:
            continue
        clarifications = _clarifications_for(dec, rfq)
        if not clarifications:
            continue

        ref = dec.quote_code or f"oferta {dec.quote_label}"
        numbered = "\n".join(f"{i}. {c}" for i, c in enumerate(clarifications, start=1))
        # El cuerpo contiene solo información del propio proveedor: sin precios ni nombres de competidores,
        # sin rutas de archivos internos y sin notas del sistema (que viven en los metadatos del borrador).
        body = (
            f"Estimado equipo de {dec.supplier_name}:\n\n"
            f"Gracias por su cotización {ref} para la solicitud {rfq.rfq_id} ({rfq.title}). "
            "Para continuar con la evaluación técnica y comercial, necesitamos aclarar lo siguiente:\n\n"
            f"{numbered}\n\n"
            "Quedamos atentos a su respuesta.\n\n"
            "Saludos cordiales,\n"
            "[Nombre del responsable]\n"
            "[Cargo] | Ingeniería y Compras"
        )

        drafts.append(
            SupplierDraft(
                draft_id=f"BORRADOR-{rfq.rfq_id}-{dec.quote_label}",
                supplier_name=dec.supplier_name,
                quote_label=dec.quote_label,
                subject=f"{rfq.rfq_id} | Aclaraciones sobre su cotización {ref}",
                body=body,
                requested_clarifications=clarifications,
            )
        )
    return drafts
