"""Patient service - first draft (intentionally messy for the report).

This file is committed in its messy form first so the refactor diff later in
git history is meaningful coursework evidence. The eventual refactor will:

* extract the duplicated validation block into a helper,
* delegate field cleaning to ``hms.utils.validation``,
* flatten the nested if/else in ``update_patient``.
"""

from __future__ import annotations

from typing import List

from hms.models.patient import Patient
from hms.repository.patient_repository import PatientRepository
from hms.utils.exceptions import InvalidInputError, PatientNotFoundError


class PatientService:
    """Business rules for patient CRUD (messy first draft)."""

    def __init__(self, repo: PatientRepository) -> None:
        self.repo = repo

    def create_patient(
        self,
        name: str,
        age,
        gender: str,
        contact: str,
        diagnosis: str = "",
    ) -> Patient:
        # duplicated validation - same block appears in update_patient below
        if name is None or str(name).strip() == "":
            raise InvalidInputError("name must not be empty.")
        if contact is None or str(contact).strip() == "":
            raise InvalidInputError("contact must not be empty.")
        try:
            age_int = int(age)
        except Exception:
            raise InvalidInputError("age must be an integer.")
        if age_int <= 0:
            raise InvalidInputError("age must be greater than zero.")
        if gender is None or str(gender).strip().upper() not in ("M", "F", "O"):
            raise InvalidInputError("gender must be one of M, F, O.")
        p = Patient(
            name=str(name).strip(),
            age=age_int,
            gender=str(gender).strip().upper(),
            contact=str(contact).strip(),
            diagnosis=(diagnosis or "").strip(),
        )
        return self.repo.add(p)

    def get_patient(self, patient_id: int) -> Patient:
        p = self.repo.get(patient_id)
        if p is None:
            raise PatientNotFoundError(f"No patient with id={patient_id}.")
        return p

    def list_patients(self) -> List[Patient]:
        return self.repo.list_all()

    def update_patient(
        self,
        patient_id: int,
        name: str,
        age,
        gender: str,
        contact: str,
        diagnosis: str = "",
    ) -> Patient:
        # duplicated validation block (same as create_patient above)
        if name is None or str(name).strip() == "":
            raise InvalidInputError("name must not be empty.")
        if contact is None or str(contact).strip() == "":
            raise InvalidInputError("contact must not be empty.")
        try:
            age_int = int(age)
        except Exception:
            raise InvalidInputError("age must be an integer.")
        if age_int <= 0:
            raise InvalidInputError("age must be greater than zero.")
        if gender is None or str(gender).strip().upper() not in ("M", "F", "O"):
            raise InvalidInputError("gender must be one of M, F, O.")
        # also nested if/else that the refactor will flatten
        existing = self.repo.get(patient_id)
        if existing is None:
            raise PatientNotFoundError(f"No patient with id={patient_id}.")
        else:
            existing.name = str(name).strip()
            existing.age = age_int
            existing.gender = str(gender).strip().upper()
            existing.contact = str(contact).strip()
            existing.diagnosis = (diagnosis or "").strip()
            ok = self.repo.update(existing)
            if ok:
                return existing
            else:
                raise PatientNotFoundError(
                    f"No patient with id={patient_id}."
                )

    def delete_patient(self, patient_id: int) -> None:
        ok = self.repo.delete(patient_id)
        if not ok:
            raise PatientNotFoundError(f"No patient with id={patient_id}.")
