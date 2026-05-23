"""Tests for the AppointmentService business rules.

Focus is on the booking-rule edge cases the rubric calls out:
double-booking prevention, slot canonicalisation, foreign-key validation,
and cancel-then-rebook behaviour.
"""

from __future__ import annotations

import pytest

from hms.repository.appointment_repository import AppointmentRepository
from hms.repository.doctor_repository import DoctorRepository
from hms.repository.patient_repository import PatientRepository
from hms.services.appointment_service import AppointmentService
from hms.services.doctor_service import DoctorService
from hms.services.patient_service import PatientService
from hms.utils.exceptions import (
    AppointmentNotFoundError,
    DoctorNotFoundError,
    InvalidInputError,
    PatientNotFoundError,
    SlotUnavailableError,
)


@pytest.fixture()
def services(conn):
    patients = PatientService(PatientRepository(conn))
    doctors = DoctorService(DoctorRepository(conn))
    appointments = AppointmentService(
        AppointmentRepository(conn), patients, doctors
    )
    return patients, doctors, appointments


@pytest.fixture()
def seeded(services):
    patients, doctors, appointments = services
    p = patients.create_patient(name="Ali", age=30, gender="M", contact="x")
    d = doctors.add_doctor(name="Dr. Sara", specialization="Cardiology")
    return p, d, appointments


def test_book_assigns_id_and_canonicalises_slot(seeded):
    p, d, appts = seeded
    a = appts.book(patient_id=p.id, doctor_id=d.id, slot="2026-06-01 9:00")
    assert a.id is not None
    assert a.slot == "2026-06-01 09:00"
    assert a.status == "BOOKED"


def test_double_booking_same_doctor_same_slot_raises(seeded):
    p, d, appts = seeded
    appts.book(patient_id=p.id, doctor_id=d.id, slot="2026-06-01 09:00")
    with pytest.raises(SlotUnavailableError):
        appts.book(patient_id=p.id, doctor_id=d.id, slot="2026-06-01 09:00")


def test_double_booking_check_uses_canonical_form(seeded):
    """Two visually different but semantically equal strings still collide."""
    p, d, appts = seeded
    appts.book(patient_id=p.id, doctor_id=d.id, slot="2026-06-01 09:00")
    with pytest.raises(SlotUnavailableError):
        appts.book(patient_id=p.id, doctor_id=d.id, slot="2026-06-01 9:00")


def test_same_slot_different_doctor_is_allowed(services):
    patients, doctors, appts = services
    p = patients.create_patient(name="Ali", age=30, gender="M", contact="x")
    d1 = doctors.add_doctor(name="A", specialization="Cardiology")
    d2 = doctors.add_doctor(name="B", specialization="Neurology")
    a1 = appts.book(patient_id=p.id, doctor_id=d1.id, slot="2026-06-01 09:00")
    a2 = appts.book(patient_id=p.id, doctor_id=d2.id, slot="2026-06-01 09:00")
    assert a1.id != a2.id


def test_cancel_then_rebook_succeeds(seeded):
    p, d, appts = seeded
    a = appts.book(patient_id=p.id, doctor_id=d.id, slot="2026-06-01 09:00")
    appts.cancel(a.id)
    # slot is free again because the cancelled row is no longer active
    a2 = appts.book(patient_id=p.id, doctor_id=d.id, slot="2026-06-01 09:00")
    assert a2.status == "BOOKED"


def test_cancel_twice_raises_invalid_input(seeded):
    p, d, appts = seeded
    a = appts.book(patient_id=p.id, doctor_id=d.id, slot="2026-06-01 09:00")
    appts.cancel(a.id)
    with pytest.raises(InvalidInputError):
        appts.cancel(a.id)


def test_book_unknown_patient_raises(services):
    _, doctors, appts = services
    d = doctors.add_doctor(name="X", specialization="ENT")
    with pytest.raises(PatientNotFoundError):
        appts.book(patient_id=999, doctor_id=d.id, slot="2026-06-01 09:00")


def test_book_unknown_doctor_raises(services):
    patients, _, appts = services
    p = patients.create_patient(name="Ali", age=30, gender="M", contact="x")
    with pytest.raises(DoctorNotFoundError):
        appts.book(patient_id=p.id, doctor_id=999, slot="2026-06-01 09:00")


@pytest.mark.parametrize(
    "bad_slot",
    ["", "not a date", "2026/06/01 09:00", "2026-13-01 09:00"],
)
def test_book_invalid_slot_raises(seeded, bad_slot):
    p, d, appts = seeded
    with pytest.raises(InvalidInputError):
        appts.book(patient_id=p.id, doctor_id=d.id, slot=bad_slot)


def test_get_missing_appointment_raises(services):
    _, _, appts = services
    with pytest.raises(AppointmentNotFoundError):
        appts.get_appointment(404)


def test_list_for_patient_filters_correctly(services):
    patients, doctors, appts = services
    p1 = patients.create_patient(name="A", age=30, gender="M", contact="x")
    p2 = patients.create_patient(name="B", age=30, gender="M", contact="x")
    d = doctors.add_doctor(name="X", specialization="ENT")
    appts.book(patient_id=p1.id, doctor_id=d.id, slot="2026-06-01 09:00")
    appts.book(patient_id=p1.id, doctor_id=d.id, slot="2026-06-01 10:00")
    appts.book(patient_id=p2.id, doctor_id=d.id, slot="2026-06-01 11:00")
    assert len(appts.list_for_patient(p1.id)) == 2
    assert len(appts.list_for_patient(p2.id)) == 1
