"""Doctor domain model."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class Doctor:
    """A staff doctor with one primary specialization."""

    name: str
    specialization: str
    id: Optional[int] = None
