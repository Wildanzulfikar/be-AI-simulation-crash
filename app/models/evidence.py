from sqlalchemy import Column, BigInteger, String, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


class Evidence(Base):
    __tablename__ = "evidences"

    id = Column(BigInteger, primary_key=True, index=True, autoincrement=True)
    case_id = Column(BigInteger, ForeignKey("cases.id"), nullable=False)
    jenis_bukti = Column(String(100), nullable=False)
    path_file = Column(String(500), nullable=False)

    case = relationship("Case", back_populates="evidences")