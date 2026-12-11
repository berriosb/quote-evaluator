from __future__ import annotations

from decimal import Decimal

FIELD_LABELS_ES = {
    "power": "potencia",
    "price": "precio y moneda",
    "delivery_days": "plazo de entrega",
    "warranty_months": "garantía",
}


def es_num(value: Decimal | int | float, decimals: int = 0) -> str:
    """Formato numérico chileno/español: 185000 -> '185.000'; 154.17 -> '154,17'."""
    text = f"{value:,.{decimals}f}"
    return text.replace(",", "_").replace(".", ",").replace("_", ".")


def usd(value: Decimal | None) -> str:
    if value is None:
        return "—"
    decimals = 0 if Decimal(value) == Decimal(value).to_integral_value() else 2
    return f"USD {es_num(value, decimals)}"
