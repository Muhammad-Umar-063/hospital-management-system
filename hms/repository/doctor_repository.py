"""SQLite repository for the Doctor entity."""

from __future__ import annotations

import sqlite3
from typing import List, Optional

from hms.models.doctor import Doctor

_COLUMNS = "id, name, specialization"


class DoctorRepository:
    """Persists Doctor rows in SQLite."""

    def __init__(self, conn: sqlite3.Connection) -> None:
        self.conn = conn

    @staticmethod
    def _row_to_doctor(row: sqlite3.Row) -> Doctor:
        return Doctor(
            id=row["id"],
            name=row["name"],
            specialization=row["specialization"],
        )

    def add(self, doctor: Doctor) -> Doctor:
        cur = self.conn.execute(
            "INSERT INTO doctors (name, specialization) VALUES (?, ?)",
            (doctor.name, doctor.specialization),
        )
        self.conn.commit()
        doctor.id = cur.lastrowid
        return doctor

    def get(self, doctor_id: int) -> Optional[Doctor]:
        row = self.conn.execute(
            f"SELECT {_COLUMNS} FROM doctors WHERE id = ?",
            (doctor_id,),
        ).fetchone()
        return self._row_to_doctor(row) if row else None

    def list_all(self) -> List[Doctor]:
        rows = self.conn.execute(
            f"SELECT {_COLUMNS} FROM doctors ORDER BY id"
        ).fetchall()
        return [self._row_to_doctor(r) for r in rows]

    def find_by_specialization(self, specialization: str) -> List[Doctor]:
        rows = self.conn.execute(
            f"SELECT {_COLUMNS} FROM doctors "
            "WHERE LOWER(specialization) = LOWER(?) ORDER BY id",
            (specialization,),
        ).fetchall()
        return [self._row_to_doctor(r) for r in rows]
