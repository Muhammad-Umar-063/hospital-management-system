"""Patient domain model."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class Patient:
    """A hospital patient.

    ``id`` is ``None`` for instances that have not yet been persisted; the
    repository populates it after ``INSERT``.
    """

    name: str
    age: int
    gender: str
    contact: str
    diagnosis: str = ""
    id: Optional[int] = None
