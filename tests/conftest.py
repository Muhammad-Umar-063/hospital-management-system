"""Shared pytest fixtures.

Every test that needs persistence asks for the ``conn`` fixture, which yields
an in-memory SQLite connection with the schema already initialised. Using
``:memory:`` keeps the suite fast and side-effect-free.
"""

from __future__ import annotations

import pytest

from hms.repository.database import get_connection, init_db


@pytest.fixture()
def conn():
    """Yield a fresh in-memory SQLite connection per test."""
    connection = get_connection(":memory:")
    init_db(connection)
    try:
        yield connection
    finally:
        connection.close()
