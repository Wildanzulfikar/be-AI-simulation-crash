from pydantic import BaseModel
from datetime import datetime


class ReportListItem(BaseModel):
    case_id: int
    case_ref: str
    judul_kasus: str
    tanggal: datetime
    filename: str

    class Config:
        from_attributes = True