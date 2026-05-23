"""Billing domain models."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class BillItem:
    """A single line item on a bill (e.g. 'X-ray', 500)."""

    description: str
    amount: float
    id: Optional[int] = None
    bill_id: Optional[int] = None


@dataclass
class Bill:
    """A patient bill: a consultation fee plus zero or more line items.

    The ``total`` is computed, not stored, so it cannot drift from the items.
    """

    patient_id: int
    consultation_fee: float
    paid: bool = False
    items: List[BillItem] = field(default_factory=list)
    id: Optional[int] = None

    @property
    def total(self) -> float:
        return self.consultation_fee + sum(item.amount for item in self.items)
