"""Tests for the BillingService business rules.

Focus areas: total computation, validation of fee/items, paid-state
transitions, and refusal to mutate a settled bill.
"""

from __future__ import annotations

import pytest

from hms.repository.bill_repository import BillRepository
from hms.repository.patient_repository import PatientRepository
from hms.services.billing_service import BillingService
from hms.services.patient_service import PatientService
from hms.utils.exceptions import (
    BillNotFoundError,
    InvalidInputError,
    PatientNotFoundError,
)


@pytest.fixture()
def services(conn):
    patients = PatientService(PatientRepository(conn))
    billing = BillingService(BillRepository(conn), patients)
    return patients, billing


@pytest.fixture()
def patient(services):
    patients, _ = services
    return patients.create_patient(
        name="Ali", age=30, gender="M", contact="x"
    )


def test_generate_bill_consultation_only(services, patient):
    _, billing = services
    bill = billing.generate_bill(patient.id, 500, items=[])
    assert bill.id is not None
    assert bill.total == 500
    assert bill.paid is False


def test_generate_bill_sums_consultation_and_items(services, patient):
    _, billing = services
    bill = billing.generate_bill(
        patient.id,
        consultation_fee=500,
        items=[("X-ray", 1500), ("Blood test", 250)],
    )
    assert bill.total == 500 + 1500 + 250
    fetched = billing.get_bill(bill.id)
    assert {item.description for item in fetched.items} == {
        "X-ray",
        "Blood test",
    }
    assert fetched.total == bill.total


def test_add_item_updates_total(services, patient):
    _, billing = services
    bill = billing.generate_bill(patient.id, 500, [])
    bill = billing.add_item(bill.id, "Medicine", 300)
    assert bill.total == 800


def test_cannot_modify_paid_bill(services, patient):
    _, billing = services
    bill = billing.generate_bill(patient.id, 500, [])
    billing.mark_paid(bill.id)
    with pytest.raises(InvalidInputError):
        billing.add_item(bill.id, "Late fee", 100)


def test_double_mark_paid_raises(services, patient):
    _, billing = services
    bill = billing.generate_bill(patient.id, 500, [])
    billing.mark_paid(bill.id)
    with pytest.raises(InvalidInputError):
        billing.mark_paid(bill.id)


@pytest.mark.parametrize("bad_fee", [-1, "abc"])
def test_invalid_consultation_fee_raises(services, patient, bad_fee):
    _, billing = services
    with pytest.raises(InvalidInputError):
        billing.generate_bill(patient.id, bad_fee, [])


def test_invalid_item_amount_raises(services, patient):
    _, billing = services
    with pytest.raises(InvalidInputError):
        billing.generate_bill(patient.id, 500, [("X-ray", -50)])


def test_invalid_item_description_raises(services, patient):
    _, billing = services
    with pytest.raises(InvalidInputError):
        billing.generate_bill(patient.id, 500, [("", 100)])


def test_generate_bill_unknown_patient_raises(services):
    _, billing = services
    with pytest.raises(PatientNotFoundError):
        billing.generate_bill(999, 500, [])


def test_get_missing_bill_raises(services):
    _, billing = services
    with pytest.raises(BillNotFoundError):
        billing.get_bill(404)


def test_total_helper_matches_property(services, patient):
    _, billing = services
    bill = billing.generate_bill(
        patient.id, 200, items=[("A", 100), ("B", 50)]
    )
    assert billing.total(bill.id) == 350


def test_list_for_patient_returns_only_that_patient(services):
    patients, billing = services
    p1 = patients.create_patient(name="A", age=20, gender="M", contact="x")
    p2 = patients.create_patient(name="B", age=20, gender="M", contact="x")
    billing.generate_bill(p1.id, 100, [])
    billing.generate_bill(p1.id, 200, [])
    billing.generate_bill(p2.id, 300, [])
    assert len(billing.list_for_patient(p1.id)) == 2
    assert len(billing.list_for_patient(p2.id)) == 1
