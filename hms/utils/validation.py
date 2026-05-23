"""Reusable input-validation helpers.

Every helper either returns a cleaned value or raises
:class:`hms.utils.exceptions.InvalidInputError`. The service layer uses these
to reject bad data at the entry point so repositories can trust their inputs.
"""

from __future__ import annotations

from datetime import datetime
from typing import Iterable

from hms.utils.exceptions import InvalidInputError

ALLOWED_GENDERS = ("M", "F", "O")


def require_non_empty(value: str, field: str) -> str:
    """Return ``value`` stripped, or raise if it is empty/whitespace."""
    if value is None or not str(value).strip():
        raise InvalidInputError(f"{field} must not be empty.")
    return str(value).strip()


def require_positive_int(value: object, field: str) -> int:
    """Coerce ``value`` to ``int`` and require it to be > 0."""
    try:
        ivalue = int(value)  # type: ignore[arg-type]
    except (TypeError, ValueError) as exc:
        raise InvalidInputError(f"{field} must be an integer.") from exc
    if ivalue <= 0:
        raise InvalidInputError(f"{field} must be greater than zero.")
    return ivalue


def require_non_negative_number(value: object, field: str) -> float:
    """Coerce ``value`` to ``float`` and require it to be >= 0."""
    try:
        fvalue = float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError) as exc:
        raise InvalidInputError(f"{field} must be a number.") from exc
    if fvalue < 0:
        raise InvalidInputError(f"{field} must not be negative.")
    return fvalue


def require_one_of(value: str, allowed: Iterable[str], field: str) -> str:
    """Return ``value`` uppercased, or raise if not in ``allowed``."""
    cleaned = require_non_empty(value, field).upper()
    if cleaned not in tuple(allowed):
        raise InvalidInputError(
            f"{field} must be one of {', '.join(allowed)} (got {value!r})."
        )
    return cleaned


def require_iso_datetime(value: str, field: str) -> str:
    """Validate an ISO-8601 ``YYYY-MM-DD HH:MM`` slot string.

    The stored format is canonicalised so different inputs that resolve to the
    same instant (e.g. ``"2026-01-01 9:00"`` vs ``"2026-01-01 09:00"``) cannot
    sneak past the doctor double-booking check.
    """
    cleaned = require_non_empty(value, field)
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M"):
        try:
            return datetime.strptime(cleaned, fmt).strftime("%Y-%m-%d %H:%M")
        except ValueError:
            continue
    raise InvalidInputError(
        f"{field} must be an ISO date-time like '2026-01-01 09:00'."
    )
