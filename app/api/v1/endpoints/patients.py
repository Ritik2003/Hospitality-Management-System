import uuid

from fastapi import APIRouter, Depends, HTTPException, Path, Query, status

from app.api.deps import get_patient_service
from app.core.exceptions import DuplicateResourceError, NotFoundError
from app.schemas.common import SortField, SortOrder
from app.schemas.patient import (
    PaginatedPatients,
    PatientCreate,
    PatientResponse,
    PatientUpdate,
)
from app.services.patient_service import PatientService

router = APIRouter(prefix="/patients", tags=["Patients"])


@router.get("", response_model=PaginatedPatients, summary="List patients (paginated, cached)")
def list_patients(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    service: PatientService = Depends(get_patient_service),
):
    return service.list_patients(page=page, page_size=page_size)


@router.get("/sort", response_model=list[PatientResponse], summary="Sort patients by height/weight/bmi/age")
def sort_patients(
    sort_by: SortField = Query(..., description="Field to sort on"),
    order: SortOrder = Query(SortOrder.asc, description="asc or desc"),
    service: PatientService = Depends(get_patient_service),
):
    return service.sort_patients(sort_by=sort_by, order=order)


@router.get("/{patient_id}", response_model=PatientResponse, summary="Get a single patient by id")
def get_patient(
    patient_id: uuid.UUID = Path(..., description="UUID of the patient", examples=["b3f1c1a0-1234-4a1b-9c1d-abcdef123456"]),
    service: PatientService = Depends(get_patient_service),
):
    try:
        return service.get_patient(patient_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)


@router.post("", response_model=PatientResponse, status_code=status.HTTP_201_CREATED, summary="Create a patient")
def create_patient(
    payload: PatientCreate,
    service: PatientService = Depends(get_patient_service),
):
    try:
        return service.create_patient(payload)
    except DuplicateResourceError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=e.message)


@router.patch("/{patient_id}", response_model=PatientResponse, summary="Partially update a patient")
def update_patient(
    patient_id: uuid.UUID,
    payload: PatientUpdate,
    service: PatientService = Depends(get_patient_service),
):
    try:
        return service.update_patient(patient_id, payload)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)
    except DuplicateResourceError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=e.message)


@router.delete("/{patient_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a patient")
def delete_patient(
    patient_id: uuid.UUID,
    service: PatientService = Depends(get_patient_service),
):
    try:
        service.delete_patient(patient_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)
