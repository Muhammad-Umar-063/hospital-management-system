"""SQLite connection management and schema initialisation.

A single function :func:`get_connection` returns a ``sqlite3.Connection`` that
has foreign-keys enabled and rows returned as :class:`sqlite3.Row` objects.
The function accepts a path (or the special string ``":memory:"`` used by the
unit tests) so the same code-path works for production and for fast in-memory
tests.

:func:`init_db` is idempotent: calling it twice on the same connection is a
no-op because every ``CREATE TABLE`` uses ``IF NOT EXISTS``.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Union

DB_PATH_DEFAULT = "hms.db"
PathLike = Union[str, Path]


def get_connection(db_path: PathLike = DB_PATH_DEFAULT) -> sqlite3.Connection:
    """Open a SQLite connection configured for this project.

    ``check_same_thread=False`` is *not* set: HMS is a single-threaded CLI and
    keeping the default helps catch accidental thread misuse.
    """
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    """Create every table the application needs if it does not yet exist."""
    cur = conn.cursor()
    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS patients (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            name      TEXT    NOT NULL,
            age       INTEGER NOT NULL,
            gender    TEXT    NOT NULL,
            contact   TEXT    NOT NULL,
            diagnosis TEXT    NOT NULL DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS doctors (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            name           TEXT    NOT NULL,
            specialization TEXT    NOT NULL
        );

        CREATE TABLE IF NOT EXISTS appointments (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
            doctor_id  INTEGER NOT NULL REFERENCES doctors(id)  ON DELETE CASCADE,
            slot       TEXT    NOT NULL,
            status     TEXT    NOT NULL DEFAULT 'BOOKED',
            UNIQUE (doctor_id, slot, status)
        );

        CREATE TABLE IF NOT EXISTS bills (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id      INTEGER NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
            consultation_fee REAL    NOT NULL,
            paid            INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS bill_items (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            bill_id     INTEGER NOT NULL REFERENCES bills(id) ON DELETE CASCADE,
            description TEXT    NOT NULL,
            amount      REAL    NOT NULL
        );
        """
    )
    conn.commit()
