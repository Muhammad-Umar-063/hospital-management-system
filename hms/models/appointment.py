"""Appointment domain model."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class Appointment:
    """A booking that links a patient to a doctor at a specific time slot.

    ``slot`` is stored as the canonical ISO string ``"YYYY-MM-DD HH:MM"`` so
    the database can enforce uniqueness per ``(doctor_id, slot)`` for the
    double-booking guard.
    """

    patient_id: int
    doctor_id: int
    slot: str
    status: str = "BOOKED"
    id: Optional[int] = None
