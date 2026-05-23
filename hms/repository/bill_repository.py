"""SQLite repository for bills and their line items.

Bills and items live in two tables but the repository hides that: ``get``
always returns a fully-populated :class:`Bill` (items included) and ``add``
inserts both rows in the same transaction.
"""

from __future__ import annotations

import sqlite3
from typing import List, Optional

from hms.models.bill import Bill, BillItem

_BILL_COLUMNS = "id, patient_id, consultation_fee, paid"
_ITEM_COLUMNS = "id, bill_id, description, amount"


class BillRepository:
    """Persists Bill and BillItem rows in SQLite."""

    def __init__(self, conn: sqlite3.Connection) -> None:
        self.conn = conn

    @staticmethod
    def _row_to_bill(row: sqlite3.Row) -> Bill:
        return Bill(
            id=row["id"],
            patient_id=row["patient_id"],
            consultation_fee=row["consultation_fee"],
            paid=bool(row["paid"]),
        )

    @staticmethod
    def _row_to_item(row: sqlite3.Row) -> BillItem:
        return BillItem(
            id=row["id"],
            bill_id=row["bill_id"],
            description=row["description"],
            amount=row["amount"],
        )

    def add(self, bill: Bill) -> Bill:
        cur = self.conn.execute(
            "INSERT INTO bills (patient_id, consultation_fee, paid) "
            "VALUES (?, ?, ?)",
            (bill.patient_id, bill.consultation_fee, int(bill.paid)),
        )
        bill.id = cur.lastrowid
        for item in bill.items:
            self._insert_item(bill.id, item)
        self.conn.commit()
        return bill

    def _insert_item(self, bill_id: int, item: BillItem) -> None:
        cur = self.conn.execute(
            "INSERT INTO bill_items (bill_id, description, amount) "
            "VALUES (?, ?, ?)",
            (bill_id, item.description, item.amount),
        )
        item.id = cur.lastrowid
        item.bill_id = bill_id

    def add_item(self, bill_id: int, item: BillItem) -> BillItem:
        self._insert_item(bill_id, item)
        self.conn.commit()
        return item

    def get(self, bill_id: int) -> Optional[Bill]:
        row = self.conn.execute(
            f"SELECT {_BILL_COLUMNS} FROM bills WHERE id = ?",
            (bill_id,),
        ).fetchone()
        if row is None:
            return None
        bill = self._row_to_bill(row)
        bill.items = self._items_for_bill(bill.id)
        return bill

    def list_for_patient(self, patient_id: int) -> List[Bill]:
        rows = self.conn.execute(
            f"SELECT {_BILL_COLUMNS} FROM bills "
            "WHERE patient_id = ? ORDER BY id",
            (patient_id,),
        ).fetchall()
        bills = [self._row_to_bill(r) for r in rows]
        for bill in bills:
            bill.items = self._items_for_bill(bill.id)
        return bills

    def set_paid(self, bill_id: int, paid: bool) -> bool:
        cur = self.conn.execute(
            "UPDATE bills SET paid = ? WHERE id = ?",
            (int(paid), bill_id),
        )
        self.conn.commit()
        return cur.rowcount > 0

    def _items_for_bill(self, bill_id: int) -> List[BillItem]:
        rows = self.conn.execute(
            f"SELECT {_ITEM_COLUMNS} FROM bill_items "
            "WHERE bill_id = ? ORDER BY id",
            (bill_id,),
        ).fetchall()
        return [self._row_to_item(r) for r in rows]
