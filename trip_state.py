from __future__ import annotations
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Any

CENT = Decimal("0.01")

def money(value: Any) -> Decimal:
    """Convert a value to a finite, two-decimal currency amount."""
    amount = Decimal(str(value))
    if not amount.is_finite():
        raise ValueError("Amount must be finite.")
    return amount.quantize(CENT, rounding=ROUND_HALF_UP)

@dataclass
class TripState:
    origin: str
    destination: str
    days: int
    budget: float
    interests: list[str]
    currency: str = "INR"
    chosen_items: list[dict[str, Any]] = field(default_factory=list)
    rejected_items: list[dict[str, Any]] = field(default_factory=list)
    missing_requirements: list[str] = field(default_factory=list)
    proposed_options: dict[str, list[dict[str, Any]]] = field(default_factory=dict)

    def __post_init__(self):
        self.origin = str(self.origin).strip()
        self.destination = str(self.destination).strip()
        if not self.origin or not self.destination:
            raise ValueError("Origin and destination are required.")
        if isinstance(self.days, bool) or int(self.days) != self.days or self.days < 1:
            raise ValueError("Days must be a positive whole number.")
        self.days = int(self.days)
        try:
            normalized_budget = money(self.budget)
        except (InvalidOperation, ValueError, TypeError) as exc:
            raise ValueError("Budget must be a finite positive amount.") from exc
        if normalized_budget <= 0:
            raise ValueError("Budget must be a finite positive amount.")
        self.budget = float(normalized_budget)

    @property
    def spent(self) -> float:
        total = sum((money(x["cost"]) for x in self.chosen_items), Decimal("0.00"))
        return float(total)

    @property
    def remaining_budget(self) -> float:
        return float(money(self.budget) - money(self.spent))

    def snapshot(self) -> dict[str, Any]:
        return {
            "origin": self.origin,
            "destination": self.destination,
            "days": self.days,
            "budget": self.budget,
            "spent": self.spent,
            "remaining_budget": self.remaining_budget,
            "chosen_items": list(self.chosen_items),
            "rejected_items": list(self.rejected_items),
            "missing_requirements": list(self.missing_requirements),
            "proposed_options": self.proposed_options,
        }
