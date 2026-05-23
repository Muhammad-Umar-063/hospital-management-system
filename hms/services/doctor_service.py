"""Doctor service: business rules for staff management."""

from __future__ import annotations

from typing import List

from hms.models.doctor import Doctor
from hms.repository.doctor_repository import DoctorRepository
from hms.utils.exceptions import DoctorNotFoundError
from hms.utils.validation import require_non_empty


class DoctorService:
    """Business rules for doctor records."""

    def __init__(self, repo: DoctorRepository) -> None:
        self.repo = repo

    def add_doctor(self, name: str, specialization: str) -> Doctor:
        return self.repo.add(
            Doctor(
                name=require_non_empty(name, "name"),
                specialization=require_non_empty(
                    specialization, "specialization"
                ),
            )
        )

    def get_doctor(self, doctor_id: int) -> Doctor:
        doctor = self.repo.get(doctor_id)
        if doctor is None:
            raise DoctorNotFoundError(f"No doctor with id={doctor_id}.")
        return doctor

    def list_doctors(self) -> List[Doctor]:
        return self.repo.list_all()

    def search_by_specialization(self, specialization: str) -> List[Doctor]:
        return self.repo.find_by_specialization(
            require_non_empty(specialization, "specialization")
        )
