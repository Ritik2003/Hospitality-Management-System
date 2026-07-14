import uuid

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import DuplicateResourceError, NotFoundError
from app.models.patient import Patient
from app.schemas.patient import PatientCreate, PatientUpdate


class PatientRepository:
    """
    Encapsulates all direct database access for Patient.
    Keeping raw SQLAlchemy queries here (instead of in route handlers or services)
    is standard "repository pattern" — makes the data layer swappable/testable
    and keeps business logic in the service layer clean.
    """

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, patient_id: uuid.UUID) -> Patient:
        patient = self.db.get(Patient, patient_id)
        if not patient:
            raise NotFoundError(f"Patient with id {patient_id} not found")
        return patient

    def get_by_email(self, email: str) -> Patient | None:
        stmt = select(Patient).where(Patient.email == email)
        return self.db.execute(stmt).scalar_one_or_none()

    def list_all(self, skip: int = 0, limit: int = 20) -> tuple[list[Patient], int]:
        total = self.db.execute(select(func.count()).select_from(Patient)).scalar_one()
        stmt = select(Patient).offset(skip).limit(limit)
        results = list(self.db.execute(stmt).scalars().all())
        return results, total

    def create(self, data: PatientCreate) -> Patient:
        patient = Patient(**data.model_dump())
        self.db.add(patient)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise DuplicateResourceError(f"Patient with email {data.email} already exists")
        self.db.refresh(patient)
        return patient

    def update(self, patient_id: uuid.UUID, data: PatientUpdate) -> Patient:
        patient = self.get_by_id(patient_id)
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(patient, field, value)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise DuplicateResourceError("Update violates a unique constraint")
        self.db.refresh(patient)
        return patient

    def delete(self, patient_id: uuid.UUID) -> None:
        patient = self.get_by_id(patient_id)
        self.db.delete(patient)
        self.db.commit()
