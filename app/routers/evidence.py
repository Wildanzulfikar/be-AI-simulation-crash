from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.utils.jwt import get_current_user

from app.schemas.case import EvidenceResponse
from app.services.evidence_service import EvidenceService

router = APIRouter(
    prefix="/cases/{case_id}/evidences",
    tags=["Evidences"]
)


@router.get(
    "",
    response_model=list[EvidenceResponse]
)
def get_all_evidences(
    case_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    Ambil semua evidence milik suatu kasus.
    ambil file bukti yang akan diproses.
    """
    return EvidenceService.get_all_evidences(db, case_id, current_user.id)


@router.delete(
    "/{evidence_id}"
)
def delete_evidence(
    case_id: int,
    evidence_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    Hapus evidence beserta file-nya dari lokal.
    """
    return EvidenceService.delete_evidence(db, evidence_id, current_user.id)