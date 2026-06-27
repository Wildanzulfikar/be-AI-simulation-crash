from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.utils.jwt import get_current_user
from app.schemas.report import ReportListItem
from app.services.report_service import ReportService

router = APIRouter(
    prefix="/reports",
    tags=["Reports"]
)


@router.get(
    "",
    response_model=List[ReportListItem]
)
def get_all_reports(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    show semua laporan yang tersedia (case yang sudah ada analysis result).
    """
    return ReportService.get_all_reports(db, current_user.id)


@router.get(
    "/{case_id}/download",
    response_class=StreamingResponse
)
def download_report(
    case_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    download laporan PDF untuk case tertentu.
    """
    return ReportService.generate_report(db, case_id, current_user.id)