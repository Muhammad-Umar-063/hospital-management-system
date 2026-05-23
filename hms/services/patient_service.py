"""Patient service - refactored.

Changes from the first draft:

* the duplicated validation block now lives in ``_clean_patient_fields`` and is
  called by both create and update,
* low-level checks delegate to :mod:`hms.utils.validation` helpers,
* the nested if/else in ``update_patient`` is replaced by an early raise.
"""

from __future__ import annotations

from typing import List, Tuple

from hms.models.patient import Patient
from hms.repository.patient_repository import PatientRepository
from hms.utils.exceptions import PatientNotFoundError
from hms.utils.validation import (
    ALLOWED_GENDERS,
    require_non_empty,
    require_one_of,
    require_positive_int,
)


class PatientService:
    """Business rules for patient CRUD."""

    def __init__(self, repo: PatientRepository) -> None:
        self.repo = repo

    @staticmethod
    def _clean_patient_fields(
        name: str,
        age: object,
        gender: str,
        contact: str,
        diagnosis: str,
    ) -> Tuple[str, int, str, str, str]:
        """Validate and normalise all patient input fields in one place."""
        return (
            require_non_empty(name, "name"),
            require_positive_int(age, "age"),
            require_one_of(gender, ALLOWED_GENDERS, "gender"),
            require_non_empty(contact, "contact"),
            (diagnosis or "").strip(),
        )

    def create_patient(
        self,
        name: str,
        age: object,
        gender: str,
        contact: str,
        diagnosis: str = "",
    ) -> Patient:
        name, age_i, gender, contact, diagnosis = self._clean_patient_fields(
            name, age, gender, contact, diagnosis
        )
        return self.repo.add(
            Patient(
                name=name,
                age=age_i,
                gender=gender,
                contact=contact,
                diagnosis=diagnosis,
            )
        )

    def get_patient(self, patient_id: int) -> Patient:
        patient = self.repo.get(patient_id)
        if patient is None:
            raise PatientNotFoundError(f"No patient with id={patient_id}.")
        return patient

    def list_patients(self) -> List[Patient]:
        return self.repo.list_all()

    def search_by_name(self, name_fragment: str) -> List[Patient]:
        """Used by the billing flow to find a patient by partial name."""
        return self.repo.find_by_name(
            require_non_empty(name_fragment, "name")
        )

    def update_patient(
        self,
        patient_id: int,
        name: str,
        age: object,
        gender: str,
        contact: str,
        diagnosis: str = "",
    ) -> Patient:
        name, age_i, gender, contact, diagnosis = self._clean_patient_fields(
            name, age, gender, contact, diagnosis
        )
        patient = self.get_patient(patient_id)  # raises if missing
        patient.name = name
        patient.age = age_i
        patient.gender = gender
        patient.contact = contact
        patient.diagnosis = diagnosis
        if not self.repo.update(patient):
            raise PatientNotFoundError(f"No patient with id={patient_id}.")
        return patient

    def delete_patient(self, patient_id: int) -> None:
        if not self.repo.delete(patient_id):
            raise PatientNotFoundError(f"No patient with id={patient_id}.")
