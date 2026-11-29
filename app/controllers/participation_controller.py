from sqlalchemy.orm import Session
from app.models.participation import Participation
from app.models.profile import Profile
from app.models.olympiad import Olympiad


def register_student(db: Session, student_id: int, olympiad_id: int):
    student = db.query(Profile).filter(Profile.id == student_id).first()
    if not student:
        raise ValueError("Студент не найден")

    olympiad = db.query(Olympiad).filter(Olympiad.id == olympiad_id).first()
    if not olympiad:
        raise ValueError("Олимпиада не найдена")

    existing = db.query(Participation).filter(
        Participation.student_id == student_id,
        Participation.olympiad_id == olympiad_id,
    ).first()
    if existing:
        raise ValueError("Вы уже записаны на эту олимпиаду")

    db_p = Participation(
        student_id=student_id,
        olympiad_id=olympiad_id,
        status="registered",
    )
    db.add(db_p)
    db.commit()
    db.refresh(db_p)
    return db_p


def get_participations(db: Session):
    return db.query(Participation).all()


def get_my_participations(db: Session, student_id: int):
    return db.query(Participation).filter(
        Participation.student_id == student_id
    ).all()


def delete_participation(db: Session, participation_id: int):
    p = db.query(Participation).filter(Participation.id == participation_id).first()
    if p:
        db.delete(p)
        db.commit()
    return p