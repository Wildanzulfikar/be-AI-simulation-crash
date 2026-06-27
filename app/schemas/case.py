from pydantic import BaseModel
from typing import Optional
from datetime import datetime


# -- Response Schemas --

class EvidenceResponse(BaseModel):
    id: int
    case_id: int
    jenis_bukti: str
    path_file: str

    class Config:
        from_attributes = True


class CaseResponse(BaseModel):
    id: int
    judul_kasus: str
    tanggal: datetime
    status: str
    user_id: int
    evidences: list[EvidenceResponse] = []

    class Config:
        from_attributes = True


class CaseListResponse(BaseModel):
    total: int
    page: int
    limit: int
    data: list[CaseResponse]


# -- Request Schemas --

class CaseUpdateRequest(BaseModel):
    judul_kasus: Optional[str] = None
    tanggal: Optional[datetime] = None
    status: Optional[str] = None