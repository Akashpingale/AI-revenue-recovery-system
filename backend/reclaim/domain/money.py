from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from typing import NewType

Paise = NewType("Paise", int)

ZERO = Paise(0)


class MoneyTypeError(TypeError):
    pass


def paise(value: int) -> Paise:
    if isinstance(value, bool) or not isinstance(value, int):
        raise MoneyTypeError(f"money must be int paise, got {type(value).__name__}: {value!r}")
    return Paise(value)


def from_rupees(rupees: str | int | Decimal) -> Paise:
    d = Decimal(str(rupees)) * 100
    return Paise(int(d.quantize(Decimal("1"), rounding=ROUND_HALF_UP)))


def mul(amount: Paise, factor: float) -> Paise:
    d = (Decimal(int(amount)) * Decimal(str(factor))).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    return Paise(int(d))


def add(*amounts: Paise) -> Paise:
    total = 0
    for a in amounts:
        total += int(paise(a))
    return Paise(total)


def sub(a: Paise, b: Paise) -> Paise:
    return Paise(int(paise(a)) - int(paise(b)))


def _group_indian(digits: str) -> str:
    if len(digits) <= 3:
        return digits
    head, tail = digits[:-3], digits[-3:]
    parts: list[str] = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return ",".join(parts) + "," + tail


def format_inr(amount: Paise, decimals: bool = False) -> str:
    n = int(amount)
    sign = "-" if n < 0 else ""
    n = abs(n)
    rupees, rem = divmod(n, 100)
    body = _group_indian(str(rupees))
    if decimals:
        return f"{sign}\u20b9{body}.{rem:02d}"
    if rem and rupees < 1000:
        return f"{sign}\u20b9{body}.{rem:02d}"
    return f"{sign}\u20b9{body}"


def format_inr_compact(amount: Paise) -> str:
    n = int(amount)
    sign = "-" if n < 0 else ""
    rupees = abs(n) / 100.0
    if rupees >= 10_000_000:
        return f"{sign}\u20b9{rupees / 10_000_000:.2f}Cr"
    if rupees >= 100_000:
        return f"{sign}\u20b9{rupees / 100_000:.2f}L"
    return format_inr(Paise(n))
