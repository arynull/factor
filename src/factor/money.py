"""Exact decimal helpers for money math. Never use float for money."""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal, InvalidOperation, localcontext

CENT = Decimal("0.01")

# Upper bound for any user-supplied number (qty, price, tax %, discount).
# Values at or above this are "absurdly large" and rejected before any math.
MAX_MAGNITUDE = Decimal(1000000000000)  # 1e12


def quantize_money(value: Decimal) -> Decimal:
    """Quantize to 2dp half-up, sizing precision to the value."""
    with localcontext() as ctx:
        ctx.prec = max(28, value.adjusted() + 10)
        return value.quantize(CENT, rounding=ROUND_HALF_UP)


def parse_quantity(raw: str) -> Decimal:
    """Parse a quantity: must be a finite positive number."""
    try:
        qty = Decimal(raw.strip())
    except (InvalidOperation, ValueError, AttributeError):
        raise ValueError(f"invalid quantity {raw!r}: not a number")
    if not qty.is_finite():
        raise ValueError(f"invalid quantity {raw!r}: not a finite number")
    if qty <= 0:
        raise ValueError(f"invalid quantity {raw!r}: must be positive")
    if qty >= MAX_MAGNITUDE:
        raise ValueError(f"invalid quantity {raw!r}: too large")
    return qty


def parse_unit_price(raw: str) -> Decimal:
    """Parse a unit price: must be a finite non-negative decimal, quantized to 2dp."""
    try:
        price = Decimal(raw.strip())
    except (InvalidOperation, ValueError, AttributeError):
        raise ValueError(f"invalid unit price {raw!r}: not a number")
    if not price.is_finite():
        raise ValueError(f"invalid unit price {raw!r}: not a finite number")
    if price < 0:
        raise ValueError(f"invalid unit price {raw!r}: must not be negative")
    if price >= MAX_MAGNITUDE:
        raise ValueError(f"invalid unit price {raw!r}: too large")
    return quantize_money(price)


def line_total(qty: Decimal, unit_price: Decimal) -> Decimal:
    """Exact line total, quantized to 2dp with half-up rounding."""
    with localcontext() as ctx:
        ctx.prec = max(28, len(qty.as_tuple().digits)
                       + len(unit_price.as_tuple().digits) + 10)
        return quantize_money(qty * unit_price)


def fmt_money(value: Decimal) -> str:
    """Format a Decimal as a 2dp money string."""
    return format(quantize_money(value), ".2f")


def parse_tax_pct(raw: str) -> Decimal:
    """Parse a tax percent: must be a finite decimal >= 0, quantized to 2dp."""
    try:
        pct = Decimal(raw.strip())
    except (InvalidOperation, ValueError, AttributeError):
        raise ValueError(f"invalid tax percent {raw!r}: not a number")
    if not pct.is_finite():
        raise ValueError(f"invalid tax percent {raw!r}: not a finite number")
    if pct < 0:
        raise ValueError(f"invalid tax percent {raw!r}: must not be negative")
    if pct >= MAX_MAGNITUDE:
        raise ValueError(f"invalid tax percent {raw!r}: too large")
    return quantize_money(pct)


def parse_discount(raw: str) -> Decimal:
    """Parse a fixed discount amount: finite decimal >= 0, quantized to 2dp."""
    try:
        amount = Decimal(raw.strip())
    except (InvalidOperation, ValueError, AttributeError):
        raise ValueError(f"invalid discount {raw!r}: not a number")
    if not amount.is_finite():
        raise ValueError(f"invalid discount {raw!r}: not a finite number")
    if amount < 0:
        raise ValueError(f"invalid discount {raw!r}: must not be negative")
    if amount >= MAX_MAGNITUDE:
        raise ValueError(f"invalid discount {raw!r}: too large")
    return quantize_money(amount)


def compute_totals(
    subtotal: Decimal, discount: Decimal, tax_pct: Decimal
) -> tuple[Decimal, Decimal, Decimal]:
    """Return (taxable, tax_amount, total), quantizing each step to 2dp half-up."""
    with localcontext() as ctx:
        ctx.prec = max(28, len(subtotal.as_tuple().digits)
                       + len(tax_pct.as_tuple().digits) + 10)
        taxable = quantize_money(subtotal - discount)
        tax_amount = quantize_money(taxable * tax_pct / Decimal(100))
        total = quantize_money(taxable + tax_amount)
    return taxable, tax_amount, total
