"""Billing service: generate bills, add line items, settle payment."""

from __future__ import annotations

from typing import List

from hms.models.bill import Bill, BillItem
from hms.repository.bill_repository import BillRepository
from hms.services.patient_service import PatientService
from hms.utils.exceptions import BillNotFoundError, InvalidInputError
from hms.utils.validation import (
    require_non_empty,
    require_non_negative_number,
)


class BillingService:
    """Business rules for patient billing."""

    def __init__(
        self,
        repo: BillRepository,
        patients: PatientService,
    ) -> None:
        self.repo = repo
        self.patients = patients

    def generate_bill(
        self,
        patient_id: int,
        consultation_fee: object,
        items: List[tuple] = (),
    ) -> Bill:
        """Create a new bill for a patient.

        ``items`` is an iterable of ``(description, amount)`` tuples; passing
        an empty iterable produces a consultation-fee-only bill.
        """
        self.patients.get_patient(patient_id)  # raises if missing
        fee = require_non_negative_number(consultation_fee, "consultation_fee")
        bill_items = [
            BillItem(
                description=require_non_empty(desc, "item description"),
                amount=require_non_negative_number(amount, "item amount"),
            )
            for desc, amount in items
        ]
        return self.repo.add(
            Bill(
                patient_id=patient_id,
                consultation_fee=fee,
                items=bill_items,
            )
        )

    def get_bill(self, bill_id: int) -> Bill:
        bill = self.repo.get(bill_id)
        if bill is None:
            raise BillNotFoundError(f"No bill with id={bill_id}.")
        return bill

    def add_item(self, bill_id: int, description: str, amount: object) -> Bill:
        bill = self.get_bill(bill_id)
        if bill.paid:
            raise InvalidInputError(
                f"Cannot add items to bill #{bill_id}: already paid."
            )
        self.repo.add_item(
            bill_id,
            BillItem(
                description=require_non_empty(description, "item description"),
                amount=require_non_negative_number(amount, "item amount"),
            ),
        )
        return self.get_bill(bill_id)

    def list_for_patient(self, patient_id: int) -> List[Bill]:
        self.patients.get_patient(patient_id)
        return self.repo.list_for_patient(patient_id)

    def mark_paid(self, bill_id: int) -> Bill:
        bill = self.get_bill(bill_id)
        if bill.paid:
            raise InvalidInputError(f"Bill #{bill_id} is already paid.")
        self.repo.set_paid(bill_id, True)
        bill.paid = True
        return bill

    def total(self, bill_id: int) -> float:
        """Convenience: compute the total for an existing bill."""
        return self.get_bill(bill_id).total
