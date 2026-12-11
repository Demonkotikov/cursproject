from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.db.database import Base

class Participation(Base):
    __tablename__ = "participations"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("profiles.id"), nullable=False)
    olympiad_id = Column(Integer, ForeignKey("olympiads.id"), nullable=False)
    status = Column(String(50), default="registered")
    result_place = Column(Integer, nullable=True)
    score = Column(Integer, nullable=True)

    student = relationship("Profile", back_populates="participations", lazy="selectin")
    olympiad = relationship("Olympiad", back_populates="participations", lazy="selectin")