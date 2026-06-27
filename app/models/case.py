from sqlalchemy import Column, BigInteger, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


class Case(Base):
    __tablename__ = "cases"

    id = Column(BigInteger, primary_key=True, index=True, autoincrement=True)
    judul_kasus = Column(String(255), nullable=False)
    tanggal = Column(DateTime, nullable=False)
    status = Column(String(50), nullable=False, default="open")
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    user = relationship("User", back_populates="cases")
    evidences = relationship("Evidence", back_populates="case", cascade="all, delete")
    simulation = relationship("Simulation", back_populates="case", uselist=False)
    analysis_result = relationship("AnalysisResult", back_populates="case", uselist=False)