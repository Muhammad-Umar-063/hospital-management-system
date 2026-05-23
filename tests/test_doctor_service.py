"""Tests for the DoctorService business rules."""

from __future__ import annotations

import pytest

from hms.repository.doctor_repository import DoctorRepository
from hms.services.doctor_service import DoctorService
from hms.utils.exceptions import DoctorNotFoundError, InvalidInputError


@pytest.fixture()
def service(conn):
    return DoctorService(DoctorRepository(conn))


def test_add_doctor_assigns_id(service):
    d = service.add_doctor(name="Dr. Sara", specialization="Cardiology")
    assert d.id is not None
    assert service.get_doctor(d.id).name == "Dr. Sara"


@pytest.mark.parametrize(
    "name, spec, field",
    [
        ("", "Cardiology", "name"),
        ("Dr. Sara", "", "specialization"),
    ],
)
def test_add_doctor_validation(service, name, spec, field):
    with pytest.raises(InvalidInputError) as excinfo:
        service.add_doctor(name=name, specialization=spec)
    assert field in str(excinfo.value).lower()


def test_get_missing_doctor_raises(service):
    with pytest.raises(DoctorNotFoundError):
        service.get_doctor(404)


def test_search_by_specialization_is_case_insensitive(service):
    service.add_doctor(name="A", specialization="Cardiology")
    service.add_doctor(name="B", specialization="cardiology")
    service.add_doctor(name="C", specialization="Neurology")
    matches = service.search_by_specialization("CARDIOLOGY")
    assert {d.name for d in matches} == {"A", "B"}


def test_search_by_specialization_empty_input_raises(service):
    with pytest.raises(InvalidInputError):
        service.search_by_specialization("")
