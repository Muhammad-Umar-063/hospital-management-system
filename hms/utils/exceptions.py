"""Custom exception hierarchy for the Hospital Management System.

All domain errors derive from :class:`HMSError` so the CLI can catch the whole
family in a single ``except`` block while still letting unit tests assert on a
specific subclass.
"""

from __future__ import annotations


class HMSError(Exception):
    """Base class for every domain-level exception."""


class InvalidInputError(HMSError):
    """Raised when user-supplied data fails validation."""


class PatientNotFoundError(HMSError):
    """Raised when a patient lookup by ID returns no rows."""


class DoctorNotFoundError(HMSError):
    """Raised when a doctor lookup by ID returns no rows."""


class AppointmentNotFoundError(HMSError):
    """Raised when an appointment lookup by ID returns no rows."""


class SlotUnavailableError(HMSError):
    """Raised when a doctor is already booked in the requested time slot."""


class BillNotFoundError(HMSError):
    """Raised when a bill lookup by ID returns no rows."""
