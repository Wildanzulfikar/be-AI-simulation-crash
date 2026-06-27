import os

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.evidence import Evidence
from app.models.case import Case


class EvidenceService:

    @staticmethod
    def _validate_case_owner(db: Session, case_id: int, user_id: int) -> Case:
        case = db.query(Case).filter(
            Case.id == case_id,
            Case.user_id == user_id
        ).first()
        if not case:
            raise HTTPException(status_code=404, detail="Kasus tidak ditemukan")
        return case

    @staticmethod
    def get_all_evidences(db: Session, case_id: int, user_id: int) -> list:
        EvidenceService._validate_case_owner(db, case_id, user_id)
        return db.query(Evidence).filter(Evidence.case_id == case_id).all()

    @staticmethod
    def delete_evidence(db: Session, evidence_id: int, user_id: int) -> dict:
        evidence = db.query(Evidence).filter(Evidence.id == evidence_id).first()

        if not evidence:
            raise HTTPException(status_code=404, detail="Evidence tidak ditemukan")

        EvidenceService._validate_case_owner(db, evidence.case_id, user_id)

        if os.path.exists(evidence.path_file):
            os.remove(evidence.path_file)

        db.delete(evidence)
        db.commit()
        return {"message": f"Evidence #{evidence_id} berhasil dihapus"}