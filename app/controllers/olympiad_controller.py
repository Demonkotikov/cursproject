from sqlalchemy.orm import Session
from typing import Optional
from datetime import date

from app.models.olympiad import Olympiad
from app.shemas.olympiad_schema import OlympiadCreate, OlympiadUpdate


def create_olympiad(db: Session, olympiad: OlympiadCreate):
    if olympiad.start_date > olympiad.end_date:
        raise ValueError("Дата начала не может быть позже даты окончания")
    db_olympiad = Olympiad(**olympiad.model_dump())
    db.add(db_olympiad)
    db.commit()
    db.refresh(db_olympiad)
    return db_olympiad


def get_olympiads(db: Session, year: Optional[int] = None):
    query = db.query(Olympiad)
    if year is not None:
        query = query.filter(
            Olympiad.start_date >= date(year, 1, 1),
            Olympiad.start_date <= date(year, 12, 31),
        )
    return query.all()


def get_olympiad_by_id(db: Session, olympiad_id: int):
    return db.query(Olympiad).filter(Olympiad.id == olympiad_id).first()


def delete_olympiad(db: Session, olympiad_id: int):
    olympiad = db.query(Olympiad).filter(Olympiad.id == olympiad_id).first()
    if olympiad:
        db.delete(olympiad)
        db.commit()
    return olympiad


def update_olympiad(db: Session, olympiad_id: int, update_data):
    olympiad = db.query(Olympiad).filter(Olympiad.id == olympiad_id).first()
    if not olympiad:
        return None
    if hasattr(update_data, "model_dump"):
        data = update_data.model_dump(exclude_unset=True)
    else:
        data = update_data
    for key, value in data.items():
        setattr(olympiad, key, value)
    db.commit()
    db.refresh(olympiad)
    return olympiad