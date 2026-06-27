from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, Query, UploadFile, File, Form
from sqlalchemy.orm import Session

from app.database import get_db
from app.utils.jwt import get_current_user

from app.schemas.case import (
    CaseUpdateRequest,
    CaseResponse,
    CaseListResponse
)

from app.services.case_service import CaseService

router = APIRouter(
    prefix="/cases",
    tags=["Cases"]
)


@router.post(
    "",
    response_model=CaseResponse,
    status_code=201
)
async def create_case(
    judul_kasus: str = Form(...),
    tanggal: datetime = Form(...),
    jenis_bukti: List[str] = Form(...),
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    Buat kasus baru sekaligus upload semua bukti (multipart/form-data).
    - judul_kasus: nama kasus
    - tanggal: datetime kejadian (contoh: 2026-06-27T08:12:00)
    - jenis_bukti: bisa multiple : cctv | dashcam | foto_kendaraan | foto_tkp
    - files: bisa multiple, urutan harus sama dengan jenis_bukti
    """
    return await CaseService.create_case(
        db, judul_kasus, tanggal, jenis_bukti, files, current_user.id
    )


@router.get(
    "",
    response_model=CaseListResponse
)
def get_all_cases(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return CaseService.get_all_cases(db, current_user.id, page, limit)


@router.get(
    "/{case_id}",
    response_model=CaseResponse
)
def get_case(
    case_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return CaseService.get_case_by_id(db, case_id, current_user.id)


@router.patch(
    "/{case_id}",
    response_model=CaseResponse
)
def update_case(
    case_id: int,
    request: CaseUpdateRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return CaseService.update_case(db, case_id, request, current_user.id)


@router.delete(
    "/{case_id}"
)
def delete_case(
    case_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return CaseService.delete_case(db, case_id, current_user.id)