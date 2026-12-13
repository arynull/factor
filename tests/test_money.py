from decimal import Decimal, localcontext

from factor.money import compute_totals, fmt_money, line_total


def test_huge_invoice_totals_do_not_raise():
    subtotal = line_total(Decimal("999999999999"), Decimal("999999999999.00"))
    taxable, tax_amount, total = compute_totals(
        subtotal, Decimal("0.00"), Decimal("999999999999.00")
    )
    assert taxable == subtotal
    assert tax_amount > taxable
    with localcontext() as ctx:
        ctx.prec = 60
        assert total == taxable + tax_amount
    assert fmt_money(total).endswith(".99")


def test_fmt_money_past_default_context_precision():
    assert fmt_money(Decimal("1e30")) == "1" + "0" * 30 + ".00"


def test_normal_totals_unchanged():
    assert compute_totals(Decimal("100.00"), Decimal("10.00"), Decimal("9.00")) == (
        Decimal("90.00"),
        Decimal("8.10"),
        Decimal("98.10"),
    )
    assert line_total(Decimal("2.5"), Decimal("10.00")) == Decimal("25.00")
