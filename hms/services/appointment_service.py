"""Appointment service: orchestrates the booking workflow.

The key business rule lives here: a given doctor can hold *at most one* BOOKED
appointment at the same time slot. The service checks for an existing booking
first; if one is found, it raises :class:`SlotUnavailableError`. The SQLite
``UNIQUE (doctor_id, slot, status)`` constraint in the schema is a belt-and-
braces fallback for race conditions.
"""

from __future__ import annotations

from typing import List

from hms.models.appointment import Appointment
from hms.repository.appointment_repository import AppointmentRepository
from hms.services.doctor_service import DoctorService
from hms.services.patient_service import PatientService
from hms.utils.exceptions import (
    AppointmentNotFoundError,
    InvalidInputError,
    SlotUnavailableError,
)
from hms.utils.validation import require_iso_datetime

STATUS_BOOKED = "BOOKED"
STATUS_CANCELLED = "CANCELLED"


class AppointmentService:
    """Business rules for booking and cancelling appointments."""

    def __init__(
        self,
        repo: AppointmentRepository,
        patients: PatientService,
        doctors: DoctorService,
    ) -> None:
        self.repo = repo
        self.patients = patients
        self.doctors = doctors

    def book(self, patient_id: int, doctor_id: int, slot: str) -> Appointment:
        # Foreign-key references must point to real rows; calling the sibling
        # services keeps validation in one place and gives nice error messages.
        self.patients.get_patient(patient_id)
        self.doctors.get_doctor(doctor_id)
        canonical_slot = require_iso_datetime(slot, "slot")
        if self.repo.exists_active_for_doctor(doctor_id, canonical_slot):
            raise SlotUnavailableError(
                f"Doctor #{doctor_id} is already booked at {canonical_slot}."
            )
        return self.repo.add(
            Appointment(
                patient_id=patient_id,
                doctor_id=doctor_id,
                slot=canonical_slot,
                status=STATUS_BOOKED,
            )
        )

    def get_appointment(self, appointment_id: int) -> Appointment:
        appointment = self.repo.get(appointment_id)
        if appointment is None:
            raise AppointmentNotFoundError(
                f"No appointment with id={appointment_id}."
            )
        return appointment

    def list_appointments(self) -> List[Appointment]:
        return self.repo.list_all()

    def list_for_patient(self, patient_id: int) -> List[Appointment]:
        self.patients.get_patient(patient_id)
        return self.repo.list_for_patient(patient_id)

    def last_slot_for_patient(self, patient_id: int) -> str:
        """Return the slot of the patient's most recent appointment.

        Added in the Billing increment so receipts can reference a visit
        date. Returns an empty string if the patient has no appointments yet.
        """
        appointments = self.list_for_patient(patient_id)
        return appointments[-1].slot if appointments else ""

    def cancel(self, appointment_id: int) -> Appointment:
        appointment = self.get_appointment(appointment_id)
        if appointment.status == STATUS_CANCELLED:
            raise InvalidInputError(
                f"Appointment #{appointment_id} is already cancelled."
            )
        self.repo.set_status(appointment_id, STATUS_CANCELLED)
        appointment.status = STATUS_CANCELLED
        return appointment
