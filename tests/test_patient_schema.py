import pytest
from pydantic import ValidationError

from app.schemas.patient import PatientCreate


def make_payload(**overrides):
    base = dict(
        name="nitish",
        email="nitish@example.com",
        age=29,
        gender="male",
        weight=75.2,
        height=1.72,
        married=True,
        allergies=["Pollen", " Dust "],
        contact_details={"phone": "123456789"},
    )
    base.update(overrides)
    return base


def test_valid_patient_creates_and_computes_bmi_ready_fields():
    patient = PatientCreate(**make_payload())
    assert patient.name == "Nitish"          # normalized via validator
    assert patient.allergies == ["pollen", "dust"]  # trimmed + lowercased


def test_invalid_age_raises():
    with pytest.raises(ValidationError):
        PatientCreate(**make_payload(age=150))


def test_non_positive_weight_raises():
    with pytest.raises(ValidationError):
        PatientCreate(**make_payload(weight=-5))


def test_invalid_email_raises():
    with pytest.raises(ValidationError):
        PatientCreate(**make_payload(email="not-an-email"))
