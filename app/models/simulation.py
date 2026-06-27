from sqlalchemy import Column, BigInteger, ForeignKey, String
from sqlalchemy.orm import relationship

from app.database import Base


class Simulation(Base):
    __tablename__ = "simulations"

    id = Column(BigInteger, primary_key=True, index=True, autoincrement=True)
    case_id = Column(BigInteger, ForeignKey("cases.id"), nullable=False)
    video_path = Column(String(255), nullable=False)

    case = relationship("Case", back_populates="simulation")