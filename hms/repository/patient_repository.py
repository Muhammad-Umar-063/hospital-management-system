"""SQLite repository for the Patient entity.

NOTE (intentional, for the course report): this first cut is deliberately
written in a sub-optimal, duplicated style. It works, but every method opens
its own cursor, repeats the same SELECT column list inline, and rebuilds a
``Patient`` from a row by hand. A later commit will refactor it.
"""

from __future__ import annotations

import sqlite3
from typing import List, Optional

from hms.models.patient import Patient


class PatientRepository:
    """Persists Patient rows in SQLite (messy first draft)."""

    def __init__(self, conn: sqlite3.Connection) -> None:
        self.conn = conn

    def add(self, p: Patient) -> Patient:
        c = self.conn.cursor()
        c.execute(
            "INSERT INTO patients (name, age, gender, contact, diagnosis) VALUES (?, ?, ?, ?, ?)",
            (p.name, p.age, p.gender, p.contact, p.diagnosis),
        )
        self.conn.commit()
        new_id = c.lastrowid
        # rebuild a Patient by hand (duplicated below in get/list)
        return Patient(
            name=p.name,
            age=p.age,
            gender=p.gender,
            contact=p.contact,
            diagnosis=p.diagnosis,
            id=new_id,
        )

    def get(self, patient_id: int) -> Optional[Patient]:
        c = self.conn.cursor()
        c.execute(
            "SELECT id, name, age, gender, contact, diagnosis FROM patients WHERE id = ?",
            (patient_id,),
        )
        row = c.fetchone()
        if row is None:
            return None
        # rebuild by hand again
        return Patient(
            name=row["name"],
            age=row["age"],
            gender=row["gender"],
            contact=row["contact"],
            diagnosis=row["diagnosis"],
            id=row["id"],
        )

    def list_all(self) -> List[Patient]:
        c = self.conn.cursor()
        c.execute(
            "SELECT id, name, age, gender, contact, diagnosis FROM patients ORDER BY id"
        )
        rows = c.fetchall()
        result = []
        for row in rows:
            # and again
            result.append(
                Patient(
                    name=row["name"],
                    age=row["age"],
                    gender=row["gender"],
                    contact=row["contact"],
                    diagnosis=row["diagnosis"],
                    id=row["id"],
                )
            )
        return result

    def update(self, p: Patient) -> bool:
        c = self.conn.cursor()
        c.execute(
            "UPDATE patients SET name=?, age=?, gender=?, contact=?, diagnosis=? WHERE id=?",
            (p.name, p.age, p.gender, p.contact, p.diagnosis, p.id),
        )
        self.conn.commit()
        if c.rowcount == 0:
            return False
        else:
            return True

    def delete(self, patient_id: int) -> bool:
        c = self.conn.cursor()
        c.execute("DELETE FROM patients WHERE id = ?", (patient_id,))
        self.conn.commit()
        if c.rowcount == 0:
            return False
        else:
            return True
