from __future__ import annotations

import json
import re
from decimal import Decimal
from pathlib import Path

import pytest

from quote_evaluator import extractor
from quote_evaluator.cli import main, run_pipeline
from quote_evaluator.extractor import extract_quotes_from_dir, extract_with_llm, parse_localized_number
from quote_evaluator.models import MissingKind, QuoteStatus, RFQConfig, RuleOutcome
from quote_evaluator.rules import evaluate_quotes

ROOT = Path(__file__).resolve().parents[1]
QUOTES = ROOT / "data" / "quotes"
CONFIG = ROOT / "data" / "request_config.json"


def _rfq() -> RFQConfig:
    return RFQConfig.model_validate_json(CONFIG.read_text(encoding="utf-8"))


def _evaluate_texts(tmp_path: Path, files: dict[str, str]):
    for name, text in files.items():
        (tmp_path / name).write_text(text, encoding="utf-8")
    quotes, warnings, _, _ = extract_quotes_from_dir(tmp_path)
    return {d.quote_label: d for d in evaluate_quotes(quotes, _rfq())}, warnings


QUOTE_OK = "Proveedor: {sup}\nPotencia nominal: {p}\nPrecio total: {price}\nPlazo de entrega: 10 dias\nGarantia: 12 meses\n"


# ---------------------------------------------------------------- caso del enunciado

@pytest.fixture(scope="module")
def case(tmp_path_factory):
    out = tmp_path_factory.mktemp("out")
    result, written = run_pipeline(QUOTES, CONFIG, out)
    return result, written, {d.quote_label: d for d in result.decisions}


def test_case_counts_and_governance_queue(case):
    result, _, _ = case
    assert result.total_quotes_received == 4
    assert result.unique_quotes_evaluated == 3
    assert result.llm_calls_made == 0 and result.llm_cache_hits == 0
    action_ids = {a.action_id for a in result.pending_approvals}
    assert {"GOV-TEC-B", "GOV-COM-C", "GOV-DEC-A"}.issubset(action_ids)
    assert all(a.status == "PENDING_HUMAN_APPROVAL" for a in result.pending_approvals)


def test_offer_a_is_top_and_fully_traced(case):
    _, _, d = case
    a = d["A"]
    assert (a.status, a.rank) == (QuoteStatus.ELIGIBLE, 1)
    assert a.normalized_price_usd == Decimal("185000.00")
    assert (a.delivery_days, a.warranty_months) == (21, 12)
    assert {c.rule_id for c in a.rule_checks} == {"R-DUP-001", "R-CMP-001", "R-CUR-001", "R-PWR-001"}
    assert all(c.outcome == RuleOutcome.PASS for c in a.rule_checks)
    for field in ("power", "price", "delivery_days", "warranty_months"):
        ref = a.source_citations[field]
        assert ref.file_name == "oferta_A.txt" and ref.line_number is not None
        line = (QUOTES / "oferta_A.txt").read_text(encoding="utf-8").splitlines()[ref.line_number - 1]
        assert ref.raw_excerpt == line.strip()


def test_offer_c_converted_with_given_rate_and_warranty_declared_missing(case):
    _, _, d = case
    c = d["C"]
    assert (c.status, c.rank) == (QuoteStatus.OBSERVED_MISSING_DATA, 2)
    assert c.exchange_rate_applied == Decimal("1.10")
    assert c.normalized_price_usd == Decimal("187000.00")
    assert [(m.field, m.kind) for m in c.missing] == [("warranty_months", MissingKind.DECLARED_NOT_INDICATED)]
    assert "faltante:warranty_months" in c.source_citations


def test_offer_b_kva_prp_not_converted(case):
    _, _, d = case
    b = d["B"]
    assert b.status == QuoteStatus.HOLD_TECHNICAL_AMBIGUITY
    assert b.rank is None and b.comparable_power_kw_cop is None and b.usd_per_kw_cop is None
    assert [(m.field, m.kind) for m in b.missing] == [("warranty_months", MissingKind.ABSENT)]
    pwr = next(c for c in b.rule_checks if c.rule_id == "R-PWR-001")
    assert pwr.outcome == RuleOutcome.HOLD
    assert "0.8" not in pwr.detail and "1200 kW PRP" not in pwr.detail


def test_offer_a2_exact_duplicate_of_a(case):
    _, _, d = case
    a2 = d["A2"]
    assert (a2.status, a2.duplicate_of, a2.duplicate_type) == (QuoteStatus.DUPLICATE, "A", "EXACT_DOCUMENT")
    assert a2.document_sha256 == d["A"].document_sha256
    assert a2.rank is None


def test_drafts_one_per_supplier_isolated_and_not_sent(case):
    result, written, _ = case
    drafts = {dr.quote_label: dr for dr in result.drafts}
    assert set(drafts) == {"B", "C"}
    for label, dr in drafts.items():
        assert dr.send_allowed is False and dr.status == "DRAFT_NOT_SENT"
        other = "C" if label == "B" else "B"
        assert f"Proveedor {other}" not in dr.body
        assert "185.000" not in dr.body and "USD" not in dr.body
        assert ".txt" not in dr.body
    assert "kW" in drafts["B"].body and "COP" in drafts["B"].body
    assert "no indicada" in drafts["C"].body
    eml = written["draft_B_eml"].read_text(encoding="utf-8")
    assert "X-Unsent: 1" in eml


def test_outputs_written_and_csv_utf8_bom(case):
    _, written, _ = case
    for key in ("audit_log", "report_md", "report_html", "report_csv", "draft_B_md", "draft_C_md"):
        assert written[key].exists()
    assert written["report_csv"].read_bytes().startswith(b"\xef\xbb\xbf")
    audit = json.loads(written["audit_log"].read_text(encoding="utf-8"))
    assert audit["recommendation"].startswith("La oferta A")
    assert audit["rules_version"]


# ---------------------------------------------------------------- prosa libre, reglas y bordes

def test_localized_numbers():
    assert parse_localized_number("1.200") == Decimal("1200")
    assert parse_localized_number("185.000") == Decimal("185000")
    assert parse_localized_number("1,10") == Decimal("1.10")
    assert parse_localized_number("1.250,50") == Decimal("1250.50")
    assert parse_localized_number("1,250.50") == Decimal("1250.50")


def test_free_text_email_prose_and_post_currency_extraction(tmp_path):
    d, _ = _evaluate_texts(tmp_path, {
        "oferta_P1.txt": "Estimados, ofrecemos generador de 1.250 kW COP por 170.000 EUR, entrega en 35 días, garantía no indicada.\n",
        "oferta_P2.txt": "Hola, ofertamos equipo 1.200 kW COP, precio USD $185.000, entrega 21 días y garantía de 12 meses.\n",
    })
    assert d["P1"].status == QuoteStatus.OBSERVED_MISSING_DATA
    assert d["P1"].normalized_price_usd == Decimal("187000.00")
    assert d["P1"].missing[0].kind == MissingKind.DECLARED_NOT_INDICATED
    assert d["P2"].status == QuoteStatus.ELIGIBLE and d["P2"].rank == 1
    assert d["P2"].normalized_price_usd == Decimal("185000.00")


def test_same_content_different_format_is_duplicate(tmp_path):
    d, _ = _evaluate_texts(tmp_path, {
        "oferta_X.txt": QUOTE_OK.format(sup="X", p="1.300 kW COP", price="USD 150.000"),
        "oferta_X_bis.txt": "Proveedor: X\nGarantía: 12 meses\nPrecio total: USD 150000\nPotencia: 1300 kW COP\nEntrega: 10 días\n",
    })
    assert d["X_bis"].status == QuoteStatus.DUPLICATE
    assert d["X_bis"].duplicate_type == "SAME_CONTENT"


def test_different_suppliers_same_price_not_falsely_discarded(tmp_path):
    d, _ = _evaluate_texts(tmp_path, {
        "oferta_S1.txt": QUOTE_OK.format(sup="S1", p="1.300 kW COP", price="USD 150.000"),
        "oferta_S2.txt": QUOTE_OK.format(sup="S2", p="1.300 kW COP", price="USD 150.000"),
    })
    assert d["S1"].status == QuoteStatus.ELIGIBLE
    assert d["S2"].status == QuoteStatus.ELIGIBLE
    dup_check = next(c for c in d["S2"].rule_checks if c.rule_id == "R-DUP-001")
    assert dup_check.outcome == RuleOutcome.WARN


def test_unknown_currency_blocks(tmp_path):
    d, _ = _evaluate_texts(tmp_path, {"oferta_X.txt": QUOTE_OK.format(sup="X", p="1.300 kW COP", price="BRL 900.000")})
    assert d["X"].status == QuoteStatus.BLOCKED_ERROR
    assert d["X"].normalized_price_usd is None


def test_power_without_regime_is_held(tmp_path):
    d, _ = _evaluate_texts(tmp_path, {"oferta_X.txt": QUOTE_OK.format(sup="X", p="1.300 kW", price="USD 150.000")})
    assert d["X"].status == QuoteStatus.HOLD_TECHNICAL_AMBIGUITY


def test_under_spec_rejected(tmp_path):
    d, _ = _evaluate_texts(tmp_path, {"oferta_X.txt": QUOTE_OK.format(sup="X", p="1.150 kW COP", price="USD 140.000")})
    assert d["X"].status == QuoteStatus.REJECTED_UNDER_SPEC and d["X"].rank is None


def test_broken_file_does_not_stop_batch(tmp_path):
    (tmp_path / "oferta_Z.txt").write_bytes(b"\xff\xfe\x00 basura binaria")
    d, warnings = _evaluate_texts(tmp_path, {"oferta_X.txt": QUOTE_OK.format(sup="X", p="1.300 kW COP", price="USD 150.000")})
    assert d["Z"].status == QuoteStatus.BLOCKED_ERROR
    assert d["X"].status == QuoteStatus.ELIGIBLE
    assert any("oferta_Z.txt" in w for w in warnings)


def test_auto_send_forbidden(tmp_path):
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    cfg["send_emails_enabled"] = True
    bad = tmp_path / "rfq.json"
    bad.write_text(json.dumps(cfg), encoding="utf-8")
    with pytest.raises(PermissionError):
        run_pipeline(QUOTES, bad, tmp_path / "out")


def test_cli_dry_run_writes_no_files(tmp_path):
    out = tmp_path / "should_not_exist"
    assert main(["run", "--quotes", str(QUOTES), "--config", str(CONFIG), "--out", str(out), "--dry-run"]) == 0
    assert not out.exists()


# ---------------------------------------------------------------- guardas y caché del modo LLM (sin red)

def _fake_llm_router(by_substr: dict[str, dict], counter: list[int]):
    def _call(payload, api_key, base_url, timeout):
        counter.append(1)
        prompt = payload["messages"][1]["content"]
        assert "<quote_doc>" in prompt
        for needle, resp in by_substr.items():
            if needle in prompt:
                return {"choices": [{"message": {"content": json.dumps(resp)}}],
                        "usage": {"prompt_tokens": 400, "completion_tokens": 150}}
        raise AssertionError(f"Unmatched prompt: {prompt}")
    return _call


def test_llm_valid_citations_and_sha256_cache_skips_duplicate(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "test-key-no-real")
    calls: list[int] = []
    monkeypatch.setattr(extractor, "_call_llm", _fake_llm_router({
        "COT-A-001": {
            "supplier_name": "Proveedor A", "quote_code": "COT-A-001",
            "power": {"value": 1200, "unit": "kW", "regime": "COP", "line_number": 4, "raw_excerpt": "1.200 kW COP"},
            "price": {"amount": 185000, "currency": "USD", "line_number": 5, "raw_excerpt": "USD 185.000"},
            "delivery_days": {"value": 21, "line_number": 6, "raw_excerpt": "21 dias"},
            "warranty_months": {"value": 12, "line_number": 7, "raw_excerpt": "12 meses"},
            "missing": [],
        },
        "COT-B-001": {
            "supplier_name": "Proveedor B", "quote_code": "COT-B-001",
            "power": {"value": 1500, "unit": "kVA", "regime": "PRP", "line_number": 4, "raw_excerpt": "1.500 kVA PRP"},
            "price": {"amount": 160000, "currency": "USD", "line_number": 5, "raw_excerpt": "USD 160.000"},
            "delivery_days": {"value": 14, "line_number": 6, "raw_excerpt": "14 dias"},
            "warranty_months": None, "missing": [],
        },
        "COT-C-001": {
            "supplier_name": "Proveedor C", "quote_code": "COT-C-001",
            "power": {"value": 1250, "unit": "kW", "regime": "COP", "line_number": 4, "raw_excerpt": "1.250 kW COP"},
            "price": {"amount": 170000, "currency": "EUR", "line_number": 5, "raw_excerpt": "EUR 170.000"},
            "delivery_days": {"value": 35, "line_number": 6, "raw_excerpt": "35 dias"},
            "warranty_months": None,
            "missing": [{"field": "warranty_months", "kind": "DECLARED_NOT_INDICATED", "line_number": 7, "raw_excerpt": "garantia no indicada"}],
        },
    }, calls))

    quotes, warnings, llm_calls, cache_hits = extract_quotes_from_dir(QUOTES, mode="llm", allow_llm_fallback=False)
    assert len(quotes) == 4 and warnings == []
    # 4 archivos recibidos, pero A2 comparte SHA-256 con A -> solo 3 llamadas LLM y 1 hit de caché ($0 extra)
    assert len(calls) == 3 and llm_calls == 3 and cache_hits == 1
    a2 = next(q for q in quotes if q.quote_label == "A2")
    assert a2.extraction_method == "llm_cache" and a2.estimated_llm_cost_usd == Decimal("0.000000")


def test_llm_hallucinated_unit_or_value_rejected(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "test-key-no-real")
    # Caso 1: LLM mantiene 1500 pero alucina unidad/régimen (kVA PRP -> kW COP)
    monkeypatch.setattr(extractor, "_call_llm", _fake_llm_router({
        "COT-B-001": {
            "supplier_name": "Proveedor B",
            "power": {"value": 1500, "unit": "kW", "regime": "COP", "line_number": 4, "raw_excerpt": "1.500 kVA PRP"},
            "price": None, "delivery_days": None, "warranty_months": None, "missing": [],
        },
    }, []))
    with pytest.raises(ValueError, match="alucinación"):
        extract_with_llm(QUOTES / "oferta_B.txt")

    # Caso 2: LLM convierte 1500 * 0.8 = 1200 kW COP -> también rechazado y cae a determinístico
    monkeypatch.setattr(extractor, "_call_llm", _fake_llm_router({
        "COT-B-001": {
            "supplier_name": "Proveedor B",
            "power": {"value": 1200, "unit": "kW", "regime": "COP", "line_number": 4, "raw_excerpt": "1.500 kVA PRP"},
            "price": None, "delivery_days": None, "warranty_months": None, "missing": [],
        },
    }, []))
    with pytest.raises(ValueError):
        extract_with_llm(QUOTES / "oferta_B.txt")


def test_llm_without_key(monkeypatch):
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    quotes, warnings, llm_calls, cache_hits = extract_quotes_from_dir(QUOTES, mode="llm")
    assert len(quotes) == 4 and len(warnings) == 4
    assert llm_calls == 0 and cache_hits == 0
    with pytest.raises(RuntimeError):
        extract_quotes_from_dir(QUOTES, mode="llm", allow_llm_fallback=False)


# ---------------------------------------------------------------- regresiones de auditoría

def test_pipeline_renders_unknown_currency_and_eur_duplicate_without_crash(tmp_path):
    qdir = tmp_path / "quotes"
    qdir.mkdir()
    (qdir / "oferta_C1.txt").write_text(QUOTE_OK.format(sup="C", p="1.250 kW COP", price="EUR 170.000"), encoding="utf-8")
    (qdir / "oferta_C2.txt").write_text(QUOTE_OK.format(sup="C", p="1.250 kW COP", price="EUR 170.000"), encoding="utf-8")
    (qdir / "oferta_BRL.txt").write_text(QUOTE_OK.format(sup="BR", p="1.300 kW COP", price="BRL 900.000"), encoding="utf-8")

    out = tmp_path / "out"
    code = main(["run", "--quotes", str(qdir), "--config", str(CONFIG), "--out", str(out)])
    assert code == 2
    md = (out / "reporte_comparativo.md").read_text(encoding="utf-8")
    html_out = (out / "reporte_comparativo.html").read_text(encoding="utf-8")
    assert "BRL 900.000, sin tasa" in md
    assert "Bloqueada: revisión humana requerida" in md
    assert "BRL 900.000 (sin tasa)" in html_out


def test_prose_cop_regime_not_misparsed_as_colombian_peso_price(tmp_path):
    d, _ = _evaluate_texts(tmp_path, {
        "oferta_NP.txt": "Ofrecemos generador 1.200 kW COP 21 días, precio por confirmar.\n",
    })
    assert d["NP"].status == QuoteStatus.BLOCKED_ERROR
    assert d["NP"].original_price_display is None


def test_optional_delivery_and_warranty_when_not_required(tmp_path):
    qdir = tmp_path / "quotes"
    qdir.mkdir()
    (qdir / "oferta_MIN.txt").write_text("Proveedor: M\nPotencia nominal: 1.200 kW COP\nPrecio total: USD 180.000\n", encoding="utf-8")
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    cfg["required_fields"] = ["power", "price"]
    cfg_path = tmp_path / "rfq.json"
    cfg_path.write_text(json.dumps(cfg), encoding="utf-8")

    result, _ = run_pipeline(qdir, cfg_path, tmp_path / "out")
    assert result.decisions[0].status == QuoteStatus.ELIGIBLE
    assert "None" not in result.decisions[0].rationale
    assert "None" not in result.recommendation


def test_mw_unit_mismatch_message_does_not_claim_kva(tmp_path):
    d, _ = _evaluate_texts(tmp_path, {"oferta_MW.txt": QUOTE_OK.format(sup="M", p="1,2 MW COP", price="USD 180.000")})
    assert d["MW"].status == QuoteStatus.HOLD_TECHNICAL_AMBIGUITY
    pwr = next(c for c in d["MW"].rule_checks if c.rule_id == "R-PWR-001")
    assert "kVA" not in pwr.detail and "MW" in pwr.detail


def test_csv_neutralizes_formula_injection(tmp_path):
    qdir = tmp_path / "quotes"
    qdir.mkdir()
    (qdir / "oferta_=EVIL.txt").write_text(QUOTE_OK.format(sup="=HYPERLINK()", p="1.200 kW COP", price="USD 180.000"), encoding="utf-8")
    out = tmp_path / "out"
    run_pipeline(qdir, CONFIG, out)
    csv_text = (out / "comparativo.csv").read_text(encoding="utf-8-sig")
    assert "'=EVIL" in csv_text


def test_zero_or_negative_power_or_price_rejected_by_model():
    from pydantic import ValidationError
    from quote_evaluator.models import PowerSpec, PriceSpec

    with pytest.raises(ValidationError):
        PowerSpec(value=Decimal("0"), unit="kW", regime="COP")
    with pytest.raises(ValidationError):
        PriceSpec(amount=Decimal("-100"), currency="USD")


def test_html_report_has_no_hardcoded_fixture_claims_on_custom_rfq(tmp_path):
    qdir = tmp_path / "quotes"
    qdir.mkdir()
    (qdir / "oferta_N1.txt").write_text(QUOTE_OK.format(sup="Norte", p="1.300 kW COP", price="USD 210.000"), encoding="utf-8")
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    cfg["rfq_id"] = "RFQ-REAL-2026-99"
    cfg["exchange_rate_note"] = "Tasa Banco Central oficial"
    cfg_path = tmp_path / "rfq.json"
    cfg_path.write_text(json.dumps(cfg), encoding="utf-8")

    _, written = run_pipeline(qdir, cfg_path, tmp_path / "out")
    html_out = written["report_html"].read_text(encoding="utf-8")
    assert "1.500 kVA PRP" not in html_out
    assert "A2 coincide" not in html_out
    assert "Caso demostrativo ficticio" not in html_out
    assert "Tasa Banco Central oficial" in html_out


def test_html_report_sorts_by_decision_priority_and_exposes_aria_controls(case):
    _, written, _ = case
    html_out = written["report_html"].read_text(encoding="utf-8")
    # Decision priority order in comparison table: #1 A -> #2 C -> Hold B -> Duplicate A2
    pos_a = html_out.index("data-offer='A'")
    pos_c = html_out.index("data-offer='C'")
    pos_b = html_out.index("data-offer='B'")
    pos_a2 = html_out.index("data-offer='A2'")
    assert pos_a < pos_c < pos_b < pos_a2
    assert 'role="tablist"' in html_out and 'role="tab"' in html_out and 'role="tabpanel"' in html_out
    assert "class='offer-btn'" in html_out


def test_html_report_exposes_hero_quick_comparison_and_kpis(case):
    _, written, _ = case
    html_out = written["report_html"].read_text(encoding="utf-8")
    # Rediseño: una fila por oferta en la comparación rápida, misma prioridad de decisión
    quick = re.findall(r"class='quick-row' data-select-offer='([^']+)'", html_out)
    assert quick == ["A", "C", "B", "A2"]
    # Cuatro tarjetas KPI con enlaces internos existentes
    assert html_out.count("class='kpi card'") == 4
    assert 'id=\'kpi-pending-count\'' in html_out
    assert 'id="gov-progress-fill"' in html_out
    assert 'id="gov-queue"' in html_out
    assert 'id="cmp-table"' in html_out
    # El hero no repite el detalle completo: el resumen queda en el anexo imprimible
    assert "class=\"print-summary\"" in html_out


