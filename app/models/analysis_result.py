from sqlalchemy import Column, BigInteger, ForeignKey, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


class AnalysisResult(Base):
    __tablename__ = "analysis_results"

    id = Column(BigInteger, primary_key=True, index=True, autoincrement=True)
    case_id = Column(BigInteger, ForeignKey("cases.id"), nullable=False)
    kronologi = Column(Text, nullable=False)
    confidence_score = Column(String(20), nullable=False)

    case = relationship("Case", back_populates="analysis_result")