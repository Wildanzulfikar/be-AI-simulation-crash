import os
import uuid

from datetime import datetime
from fastapi import HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.models.case import Case
from app.models.evidence import Evidence
from app.schemas.case import CaseUpdateRequest


ALLOWED_STATUS = {"open", "processing", "completed", "closed"}

ALLOWED_JENIS_BUKTI = {"cctv", "dashcam", "foto_kendaraan", "foto_tkp"}

ALLOWED_EXTENSIONS = {
    "cctv":           [".mp4", ".avi", ".mkv", ".mov"],
    "dashcam":        [".mp4", ".avi", ".mkv", ".mov"],
    "foto_kendaraan": [".jpg", ".jpeg", ".png"],
    "foto_tkp":       [".jpg", ".jpeg", ".png"],
}

UPLOAD_DIR = "storage/evidences"


class CaseService:

    @staticmethod
    def _validate_file_extension(jenis_bukti: str, filename: str) -> str:
        ext = os.path.splitext(filename)[-1].lower()
        allowed = ALLOWED_EXTENSIONS.get(jenis_bukti, [])
        if ext not in allowed:
            raise HTTPException(
                status_code=400,
                detail=f"Format file tidak valid untuk {jenis_bukti}. Diizinkan: {allowed}"
            )
        return ext

    @staticmethod
    def _get_case_owner(db: Session, case_id: int, user_id: int) -> Case:
        case = db.query(Case).filter(
            Case.id == case_id,
            Case.user_id == user_id
        ).first()
        if not case:
            raise HTTPException(status_code=404, detail="Kasus tidak ditemukan")
        return case

    @staticmethod
    async def create_case(
        db: Session,
        judul_kasus: str,
        tanggal: datetime,
        jenis_bukti_list: list[str],
        files: list[UploadFile],
        user_id: int
    ) -> Case:
        if len(jenis_bukti_list) != len(files):
            raise HTTPException(
                status_code=400,
                detail="Jumlah jenis_bukti harus sama dengan jumlah file"
            )

        for jenis_bukti in jenis_bukti_list:
            if jenis_bukti not in ALLOWED_JENIS_BUKTI:
                raise HTTPException(
                    status_code=400,
                    detail=f"Jenis bukti '{jenis_bukti}' tidak valid. Pilihan: {ALLOWED_JENIS_BUKTI}"
                )

        new_case = Case(
            judul_kasus=judul_kasus,
            tanggal=tanggal,
            status="open",
            user_id=user_id
        )
        db.add(new_case)
        db.flush() 

        for jenis_bukti, file in zip(jenis_bukti_list, files):
            ext = CaseService._validate_file_extension(jenis_bukti, file.filename)

            os.makedirs(f"{UPLOAD_DIR}/{new_case.id}", exist_ok=True)
            unique_filename = f"{uuid.uuid4()}{ext}"
            file_path = f"{UPLOAD_DIR}/{new_case.id}/{unique_filename}"

            with open(file_path, "wb") as f:
                content = await file.read()
                f.write(content)

            evidence = Evidence(
                case_id=new_case.id,
                jenis_bukti=jenis_bukti,
                path_file=file_path
            )
            db.add(evidence)

        db.commit()
        db.refresh(new_case)
        return new_case

    @staticmethod
    def get_all_cases(
        db: Session,
        user_id: int,
        page: int = 1,
        limit: int = 10
    ) -> dict:
        offset = (page - 1) * limit
        query = db.query(Case).filter(Case.user_id == user_id)
        total = query.count()
        cases = query.order_by(Case.tanggal.desc()).offset(offset).limit(limit).all()
        return {
            "total": total,
            "page": page,
            "limit": limit,
            "data": cases
        }

    @staticmethod
    def get_case_by_id(db: Session, case_id: int, user_id: int) -> Case:
        return CaseService._get_case_owner(db, case_id, user_id)

    @staticmethod
    def update_case(
        db: Session,
        case_id: int,
        request: CaseUpdateRequest,
        user_id: int
    ) -> Case:
        case = CaseService._get_case_owner(db, case_id, user_id)
        update_data = request.model_dump(exclude_unset=True)

        if "status" in update_data and update_data["status"] not in ALLOWED_STATUS:
            raise HTTPException(
                status_code=400,
                detail=f"Status tidak valid. Pilihan: {ALLOWED_STATUS}"
            )

        for field, value in update_data.items():
            setattr(case, field, value)

        db.commit()
        db.refresh(case)
        return case

    @staticmethod
    def delete_case(db: Session, case_id: int, user_id: int) -> dict:
        case = CaseService._get_case_owner(db, case_id, user_id)

        if case.status == "processing":
            raise HTTPException(
                status_code=400,
                detail="Kasus sedang diproses, tidak bisa dihapus"
            )

        db.delete(case)
        db.commit()
        return {"message": f"Kasus #{case_id} berhasil dihapus"}