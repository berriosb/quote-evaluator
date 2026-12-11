from __future__ import annotations

import argparse
import json
import os
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from typing import Literal

from quote_evaluator import __version__
from quote_evaluator.drafts import build_supplier_drafts
from quote_evaluator.extractor import extract_quotes_from_dir
from quote_evaluator.models import EvaluationResult, QuoteStatus, RFQConfig
from quote_evaluator.reporter import write_outputs
from quote_evaluator.rules import build_pending_approvals, build_recommendation, evaluate_quotes


def run_pipeline(
    quotes_dir: Path,
    config_path: Path,
    output_dir: Path,
    mode: Literal["deterministic", "llm"] = "deterministic",
    allow_llm_fallback: bool = True,
    dry_run: bool = False,
) -> tuple[EvaluationResult, dict[str, Path]]:
    """Flujo completo: extraer -> reglas -> gobernanza -> borradores -> (opcional) escritura en disco."""
    rfq = RFQConfig.model_validate_json(config_path.read_text(encoding="utf-8"))
    quotes, warnings, llm_calls, llm_cache_hits = extract_quotes_from_dir(
        quotes_dir, mode=mode, allow_llm_fallback=allow_llm_fallback
    )
    decisions = evaluate_quotes(quotes, rfq)
    drafts = build_supplier_drafts(decisions, rfq)
    pending_approvals = build_pending_approvals(decisions, drafts)

    result = EvaluationResult(
        rfq=rfq,
        generated_at_utc=datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        dry_run=dry_run,
        extractor_mode=mode,
        total_quotes_received=len(quotes),
        unique_quotes_evaluated=sum(1 for d in decisions if d.status != QuoteStatus.DUPLICATE),
        llm_calls_made=llm_calls,
        llm_cache_hits=llm_cache_hits,
        estimated_total_llm_cost_usd=sum((q.estimated_llm_cost_usd for q in quotes), start=Decimal("0.000000")),
        recommendation=build_recommendation(decisions),
        decisions=decisions,
        drafts=drafts,
        pending_approvals=pending_approvals,
        warnings=warnings,
    )
    source_texts = {
        p.name: p.read_text(encoding="utf-8", errors="replace")
        for p in sorted(quotes_dir.iterdir())
        if p.is_file() and p.suffix.lower() in {".txt", ".md"}
    }
    written = {} if dry_run else write_outputs(result, output_dir, source_texts=source_texts)
    return result, written


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="quote-eval",
        description="Evaluador auditable de cotizaciones con reglas determinísticas y borradores sin envío.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run", help="Evalúa un directorio de cotizaciones.")
    run.add_argument("--quotes", type=Path, default=Path("data/quotes"), help="Directorio con cotizaciones (.txt/.md).")
    run.add_argument("--config", type=Path, default=Path("data/request_config.json"), help="JSON de la RFQ.")
    run.add_argument("--out", type=Path, default=Path("output"), help="Directorio de salida.")
    run.add_argument(
        "--mode",
        choices=["deterministic", "llm"],
        default=os.getenv("QUOTE_EXTRACTOR_MODE", "deterministic"),
        help="Extractor: deterministic (por defecto, sin costo) o llm (opcional, requiere LLM_API_KEY).",
    )
    run.add_argument("--no-fallback", action="store_true", help="En modo llm, fallar en vez de usar el extractor determinístico.")
    run.add_argument("--dry-run", action="store_true", help="Simulación completa en memoria sin escribir archivos en disco.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    result, written = run_pipeline(
        quotes_dir=args.quotes,
        config_path=args.config,
        output_dir=args.out,
        mode=args.mode,
        allow_llm_fallback=not args.no_fallback,
        dry_run=args.dry_run,
    )
    summary = {
        "rfq_id": result.rfq.rfq_id,
        "rules_version": result.rules_version,
        "dry_run": result.dry_run,
        "recibidas": result.total_quotes_received,
        "unicas": result.unique_quotes_evaluated,
        "llm_calls": result.llm_calls_made,
        "llm_cache_hits": result.llm_cache_hits,
        "resumen": result.recommendation,
        "decisiones": [
            {
                "oferta": d.quote_label,
                "rank": d.rank,
                "estado": d.status.value,
                "precio_usd": str(d.normalized_price_usd) if d.normalized_price_usd is not None else None,
                "faltantes": [f"{m.field}:{m.kind.value}" for m in d.missing],
                "duplicado_de": d.duplicate_of,
            }
            for d in result.decisions
        ],
        "por_aprobar": [f"{a.action_id} ({a.owner_role})" for a in result.pending_approvals],
        "borradores_no_enviados": [d.draft_id for d in result.drafts],
        "advertencias": result.warnings,
        "archivos": {k: str(v) for k, v in written.items()},
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 2 if any(d.status == QuoteStatus.BLOCKED_ERROR for d in result.decisions) else 0


if __name__ == "__main__":
    raise SystemExit(main())
