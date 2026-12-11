from __future__ import annotations

from decimal import Decimal
from enum import Enum
from typing import Generic, Literal, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")

RULES_VERSION = "2026.12.1"


class SourceRef(BaseModel):
    """Trazabilidad exacta de cada dato hacia el documento original."""

    file_name: str
    line_number: int | None = None
    raw_excerpt: str
    document_sha256: str


class SourcedField(BaseModel, Generic[T]):
    """Envuelve un valor tipado junto con su referencia obligatoria a la fuente."""

    value: T
    source: SourceRef


class PowerSpec(BaseModel):
    """Potencia eléctrica con unidad y régimen explícitos (sin conversiones implícitas)."""

    value: Decimal = Field(gt=0)
    unit: str
    regime: str


class PriceSpec(BaseModel):
    """Monto económico con código de moneda ISO explícito."""

    amount: Decimal = Field(gt=0)
    currency: str


class MissingKind(str, Enum):
    """Distingue un dato ausente de uno declarado explícitamente como no indicado."""

    ABSENT = "ABSENT"
    DECLARED_NOT_INDICATED = "DECLARED_NOT_INDICATED"
    UNPARSEABLE = "UNPARSEABLE"


class MissingField(BaseModel):
    field: str
    kind: MissingKind
    reason: str
    source: SourceRef | None = None


class ExtractedQuote(BaseModel):
    """Resultado de la fase de extracción previo al motor de reglas."""

    quote_label: str
    supplier_name: str
    quote_code: str | None = None
    source_file: str
    document_sha256: str
    extraction_method: Literal["deterministic", "llm", "llm_cache", "failed"]
    power: SourcedField[PowerSpec] | None = None
    price: SourcedField[PriceSpec] | None = None
    delivery_days: SourcedField[int] | None = None
    warranty_months: SourcedField[int] | None = None
    missing: list[MissingField] = Field(default_factory=list)
    extraction_errors: list[str] = Field(default_factory=list)
    estimated_llm_cost_usd: Decimal = Decimal("0.000000")


class RFQConfig(BaseModel):
    """Parámetros oficiales de la solicitud (RFQ)."""

    rfq_id: str
    title: str
    required_power_value: Decimal
    required_power_unit: str = "kW"
    required_power_regime: str = "COP"
    target_currency: str = "USD"
    exchange_rates_to_usd: dict[str, Decimal]
    exchange_rate_note: str | None = None
    required_fields: list[str] = Field(
        default_factory=lambda: ["power", "price", "delivery_days", "warranty_months"]
    )
    send_emails_enabled: bool = False


class QuoteStatus(str, Enum):
    ELIGIBLE = "ELIGIBLE"
    OBSERVED_MISSING_DATA = "OBSERVED_MISSING_DATA"
    HOLD_TECHNICAL_AMBIGUITY = "HOLD_TECHNICAL_AMBIGUITY"
    REJECTED_UNDER_SPEC = "REJECTED_UNDER_SPEC"
    DUPLICATE = "DUPLICATE"
    BLOCKED_ERROR = "BLOCKED_ERROR"


class RuleOutcome(str, Enum):
    PASS = "PASS"
    WARN = "WARN"
    HOLD = "HOLD"
    FAIL = "FAIL"


class RuleCheck(BaseModel):
    """Evaluación estructurada y auditable de una regla versionada."""

    rule_id: str
    outcome: RuleOutcome
    detail: str


class GovernanceAction(BaseModel):
    """Acción o excepción en estado 'por aprobar' que requiere validación humana."""

    action_id: str
    quote_label: str
    owner_role: Literal["Ingeniería", "Compras", "Ingeniería y Compras"]
    status: Literal["PENDING_HUMAN_APPROVAL"] = "PENDING_HUMAN_APPROVAL"
    summary: str


class DecisionRecord(BaseModel):
    """Registro auditable de la decisión tomada sobre una cotización."""

    quote_label: str
    supplier_name: str
    quote_code: str | None = None
    source_file: str
    document_sha256: str
    content_fingerprint: str
    status: QuoteStatus
    rank: int | None = None
    comparable_power_kw_cop: Decimal | None = None
    reported_power_display: str | None = None
    normalized_price_usd: Decimal | None = None
    usd_per_kw_cop: Decimal | None = None
    original_price_display: str | None = None
    exchange_rate_applied: Decimal | None = None
    delivery_days: int | None = None
    warranty_months: int | None = None
    missing: list[MissingField] = Field(default_factory=list)
    duplicate_of: str | None = None
    duplicate_type: Literal["EXACT_DOCUMENT", "SAME_CONTENT"] | None = None
    rule_checks: list[RuleCheck] = Field(default_factory=list)
    rationale: str
    source_citations: dict[str, SourceRef] = Field(default_factory=dict)

    @property
    def missing_fields(self) -> list[str]:
        return [m.field for m in self.missing]


class SupplierDraft(BaseModel):
    """Borrador de consulta al proveedor sujeto a aprobación humana (nunca enviado)."""

    draft_id: str
    supplier_name: str
    quote_label: str
    subject: str
    body: str
    requested_clarifications: list[str]
    send_allowed: bool = False
    status: Literal["DRAFT_NOT_SENT"] = "DRAFT_NOT_SENT"


class EvaluationResult(BaseModel):
    """Salida consolidada del flujo completo."""

    rfq: RFQConfig
    rules_version: str = RULES_VERSION
    generated_at_utc: str
    dry_run: bool = False
    extractor_mode: str
    total_quotes_received: int
    unique_quotes_evaluated: int
    llm_calls_made: int = 0
    llm_cache_hits: int = 0
    estimated_total_llm_cost_usd: Decimal
    recommendation: str
    decisions: list[DecisionRecord]
    drafts: list[SupplierDraft]
    pending_approvals: list[GovernanceAction] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
