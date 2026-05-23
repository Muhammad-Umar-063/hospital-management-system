"""SQLite repository for the Appointment entity."""

from __future__ import annotations

import sqlite3
from typing import List, Optional

from hms.models.appointment import Appointment

_COLUMNS = "id, patient_id, doctor_id, slot, status"


class AppointmentRepository:
    """Persists Appointment rows in SQLite."""

    def __init__(self, conn: sqlite3.Connection) -> None:
        self.conn = conn

    @staticmethod
    def _row_to_appointment(row: sqlite3.Row) -> Appointment:
        return Appointment(
            id=row["id"],
            patient_id=row["patient_id"],
            doctor_id=row["doctor_id"],
            slot=row["slot"],
            status=row["status"],
        )

    def add(self, appointment: Appointment) -> Appointment:
        cur = self.conn.execute(
            "INSERT INTO appointments (patient_id, doctor_id, slot, status) "
            "VALUES (?, ?, ?, ?)",
            (
                appointment.patient_id,
                appointment.doctor_id,
                appointment.slot,
                appointment.status,
            ),
        )
        self.conn.commit()
        appointment.id = cur.lastrowid
        return appointment

    def get(self, appointment_id: int) -> Optional[Appointment]:
        row = self.conn.execute(
            f"SELECT {_COLUMNS} FROM appointments WHERE id = ?",
            (appointment_id,),
        ).fetchone()
        return self._row_to_appointment(row) if row else None

    def list_all(self) -> List[Appointment]:
        rows = self.conn.execute(
            f"SELECT {_COLUMNS} FROM appointments ORDER BY id"
        ).fetchall()
        return [self._row_to_appointment(r) for r in rows]

    def exists_active_for_doctor(self, doctor_id: int, slot: str) -> bool:
        """Return True if the doctor already has a BOOKED appointment at slot."""
        row = self.conn.execute(
            "SELECT 1 FROM appointments "
            "WHERE doctor_id = ? AND slot = ? AND status = 'BOOKED' LIMIT 1",
            (doctor_id, slot),
        ).fetchone()
        return row is not None

    def list_for_patient(self, patient_id: int) -> List[Appointment]:
        rows = self.conn.execute(
            f"SELECT {_COLUMNS} FROM appointments "
            "WHERE patient_id = ? ORDER BY id",
            (patient_id,),
        ).fetchall()
        return [self._row_to_appointment(r) for r in rows]

    def set_status(self, appointment_id: int, status: str) -> bool:
        cur = self.conn.execute(
            "UPDATE appointments SET status = ? WHERE id = ?",
            (status, appointment_id),
        )
        self.conn.commit()
        return cur.rowcount > 0
