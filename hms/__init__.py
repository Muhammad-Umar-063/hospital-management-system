"""Hospital Management System (HMS).

A small, layered CLI application implemented in pure Python + sqlite3 for an
academic Software Construction course. The package is organised into four
layers:

* ``hms.models``     - plain dataclasses for the domain entities.
* ``hms.repository`` - SQLite data-access objects (one repo per entity).
* ``hms.services``   - business rules and orchestration.
* ``hms.utils``      - custom exceptions and input validation helpers.

The CLI entry point lives in :mod:`hms.main`.
"""

__version__ = "1.0.0"
