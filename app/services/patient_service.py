import uuid

from sqlalchemy.orm import Session

from app.core.redis_client import CacheService
from app.repositories.patient_repository import PatientRepository
from app.schemas.common import SortField, SortOrder
from app.schemas.patient import PatientCreate, PatientResponse, PatientUpdate, PaginatedPatients


class PatientService:
    """
    Business logic layer. Routes call this, this calls the repository (DB)
    and the cache (Redis). Keeping this separate from the repository means
    caching/business rules can change without touching raw SQL, and can be
    unit-tested with a mocked repository.
    """

    def __init__(self, db: Session):
        self.repo = PatientRepository(db)
        self.cache = CacheService()

    def get_patient(self, patient_id: uuid.UUID) -> PatientResponse:
        cache_key = f"patient:{patient_id}"
        cached = self.cache.get(cache_key)
        if cached:
            return PatientResponse.model_validate(cached)

        patient = self.repo.get_by_id(patient_id)
        response = PatientResponse.model_validate(patient)
        self.cache.set(cache_key, response.model_dump(mode="json"))
        return response

    def list_patients(self, page: int, page_size: int) -> PaginatedPatients:
        cache_key = f"patients:page:{page}:size:{page_size}"
        cached = self.cache.get(cache_key)
        if cached:
            return PaginatedPatients.model_validate(cached)

        skip = (page - 1) * page_size
        patients, total = self.repo.list_all(skip=skip, limit=page_size)
        result = PaginatedPatients(
            total=total,
            page=page,
            page_size=page_size,
            results=[PatientResponse.model_validate(p) for p in patients],
        )
        self.cache.set(cache_key, result.model_dump(mode="json"))
        return result

    def create_patient(self, data: PatientCreate) -> PatientResponse:
        patient = self.repo.create(data)
        self._invalidate_list_cache()
        return PatientResponse.model_validate(patient)

    def update_patient(self, patient_id: uuid.UUID, data: PatientUpdate) -> PatientResponse:
        patient = self.repo.update(patient_id, data)
        self.cache.delete(f"patient:{patient_id}")
        self._invalidate_list_cache()
        return PatientResponse.model_validate(patient)

    def delete_patient(self, patient_id: uuid.UUID) -> None:
        self.repo.delete(patient_id)
        self.cache.delete(f"patient:{patient_id}")
        self._invalidate_list_cache()

    def sort_patients(self, sort_by: SortField, order: SortOrder) -> list[PatientResponse]:
        patients, _ = self.repo.list_all(skip=0, limit=1000)
        responses = [PatientResponse.model_validate(p) for p in patients]
        reverse = order == SortOrder.desc
        responses.sort(key=lambda p: getattr(p, sort_by.value), reverse=reverse)
        return responses

    def _invalidate_list_cache(self) -> None:
        self.cache.delete_pattern("patients:page:*")
