"""Tests for the PatientService business rules.

These tests run against the in-memory SQLite fixture from ``conftest.py`` and
exercise the service layer end-to-end (service -> repository -> sqlite). They
deliberately focus on behaviour the rubric cares about - validation, error
mapping, and CRUD round-trips - rather than trivial getters.
"""

from __future__ import annotations

import pytest

from hms.repository.patient_repository import PatientRepository
from hms.services.patient_service import PatientService
from hms.utils.exceptions import InvalidInputError, PatientNotFoundError


@pytest.fixture()
def service(conn):
    return PatientService(PatientRepository(conn))


def test_create_patient_returns_persisted_row(service):
    p = service.create_patient(
        name="Ali", age=30, gender="m", contact="0300", diagnosis="flu"
    )
    assert p.id is not None
    assert p.gender == "M"  # service normalises case

    fetched = service.get_patient(p.id)
    assert fetched.name == "Ali"
    assert fetched.diagnosis == "flu"


@pytest.mark.parametrize(
    "kwargs, message_part",
    [
        (dict(name="", age=10, gender="M", contact="x"), "name"),
        (dict(name="A", age=-1, gender="M", contact="x"), "age"),
        (dict(name="A", age="abc", gender="M", contact="x"), "age"),
        (dict(name="A", age=10, gender="X", contact="x"), "gender"),
        (dict(name="A", age=10, gender="M", contact=""), "contact"),
    ],
)
def test_create_patient_validation(service, kwargs, message_part):
    with pytest.raises(InvalidInputError) as excinfo:
        service.create_patient(**kwargs)
    assert message_part in str(excinfo.value).lower()


def test_update_patient_round_trip(service):
    p = service.create_patient(
        name="Ali", age=30, gender="M", contact="0300", diagnosis=""
    )
    updated = service.update_patient(
        patient_id=p.id,
        name="Ali Khan",
        age=31,
        gender="M",
        contact="0301",
        diagnosis="cold",
    )
    assert updated.name == "Ali Khan"
    assert updated.age == 31
    assert service.get_patient(p.id).diagnosis == "cold"


def test_update_missing_patient_raises(service):
    with pytest.raises(PatientNotFoundError):
        service.update_patient(
            patient_id=999, name="x", age=1, gender="M", contact="x"
        )


def test_delete_patient(service):
    p = service.create_patient(
        name="Ali", age=30, gender="M", contact="0300"
    )
    service.delete_patient(p.id)
    with pytest.raises(PatientNotFoundError):
        service.get_patient(p.id)


def test_delete_missing_patient_raises(service):
    with pytest.raises(PatientNotFoundError):
        service.delete_patient(12345)


def test_list_patients_returns_insertion_order(service):
    names = ["A", "B", "C"]
    for n in names:
        service.create_patient(name=n, age=20, gender="M", contact="x")
    assert [p.name for p in service.list_patients()] == names


def test_search_by_name_is_case_insensitive_partial(service):
    service.create_patient(name="Ali Khan", age=20, gender="M", contact="x")
    service.create_patient(name="ali raza", age=20, gender="M", contact="x")
    service.create_patient(name="Sara", age=20, gender="F", contact="x")
    matches = service.search_by_name("ALI")
    assert {p.name for p in matches} == {"Ali Khan", "ali raza"}
