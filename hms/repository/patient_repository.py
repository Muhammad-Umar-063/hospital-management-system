"""SQLite repository for the Patient entity (refactored).

The first draft of this module repeated the same SELECT column list inline
and rebuilt a :class:`Patient` from a row by hand in three different methods.
This version extracts both responsibilities into private helpers
(:meth:`_row_to_patient` and the ``_COLUMNS`` constant) so adding a new field
to ``Patient`` only requires changing one place.
"""

from __future__ import annotations

import sqlite3
from typing import List, Optional

from hms.models.patient import Patient

_COLUMNS = "id, name, age, gender, contact, diagnosis"


class PatientRepository:
    """Persists Patient rows in SQLite."""

    def __init__(self, conn: sqlite3.Connection) -> None:
        self.conn = conn

    @staticmethod
    def _row_to_patient(row: sqlite3.Row) -> Patient:
        return Patient(
            id=row["id"],
            name=row["name"],
            age=row["age"],
            gender=row["gender"],
            contact=row["contact"],
            diagnosis=row["diagnosis"],
        )

    def add(self, patient: Patient) -> Patient:
        cur = self.conn.execute(
            "INSERT INTO patients (name, age, gender, contact, diagnosis) "
            "VALUES (?, ?, ?, ?, ?)",
            (
                patient.name,
                patient.age,
                patient.gender,
                patient.contact,
                patient.diagnosis,
            ),
        )
        self.conn.commit()
        patient.id = cur.lastrowid
        return patient

    def get(self, patient_id: int) -> Optional[Patient]:
        row = self.conn.execute(
            f"SELECT {_COLUMNS} FROM patients WHERE id = ?",
            (patient_id,),
        ).fetchone()
        return self._row_to_patient(row) if row else None

    def list_all(self) -> List[Patient]:
        rows = self.conn.execute(
            f"SELECT {_COLUMNS} FROM patients ORDER BY id"
        ).fetchall()
        return [self._row_to_patient(r) for r in rows]

    def find_by_name(self, name_fragment: str) -> List[Patient]:
        """Case-insensitive partial-name lookup (added for billing UX)."""
        rows = self.conn.execute(
            f"SELECT {_COLUMNS} FROM patients "
            "WHERE LOWER(name) LIKE LOWER(?) ORDER BY id",
            (f"%{name_fragment}%",),
        ).fetchall()
        return [self._row_to_patient(r) for r in rows]

    def update(self, patient: Patient) -> bool:
        cur = self.conn.execute(
            "UPDATE patients "
            "SET name=?, age=?, gender=?, contact=?, diagnosis=? "
            "WHERE id=?",
            (
                patient.name,
                patient.age,
                patient.gender,
                patient.contact,
                patient.diagnosis,
                patient.id,
            ),
        )
        self.conn.commit()
        return cur.rowcount > 0

    def delete(self, patient_id: int) -> bool:
        cur = self.conn.execute(
            "DELETE FROM patients WHERE id = ?", (patient_id,)
        )
        self.conn.commit()
        return cur.rowcount > 0
