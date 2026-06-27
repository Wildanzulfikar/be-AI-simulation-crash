from pydantic import BaseModel
from typing import Optional


# -- Response Schemas --

class EvidenceResponse(BaseModel):
    id: int
    case_id: int
    jenis_bukti: str
    path_file: str

    class Config:
        from_attributes = True


class EvidenceListResponse(BaseModel):
    total: int
    data: list[EvidenceResponse]