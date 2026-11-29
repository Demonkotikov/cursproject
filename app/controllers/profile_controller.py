from sqlalchemy.orm import Session
from app.models.profile import Profile
from app.models.role import Role
from app.shemas.profile_schema import ProfileCreate, ProfileAdminCreate
from app.core.security import get_password_hash


def create_student(db: Session, data: ProfileCreate) -> Profile:
    """Публичная регистрация студента (роль student)."""
    student_role = db.query(Role).filter(Role.name == "student").first()
    if not student_role:
        raise ValueError("Роль 'student' не найдена в БД")
    if db.query(Profile).filter(Profile.email == data.email).first():
        raise ValueError("Пользователь с таким email уже существует")
    db_profile = Profile(
        email=data.email,
        hashed_password=get_password_hash(data.password),
        last_name=data.last_name,
        first_name=data.first_name,
        middle_name=data.middle_name,
        role_id=student_role.id,
        is_active=True,
    )
    db.add(db_profile)
    db.commit()
    db.refresh(db_profile)
    return db_profile


def create_profile_admin(db: Session, data: ProfileAdminCreate) -> Profile:
    """Создание профиля админом с явной ролью."""
    role = db.query(Role).filter(Role.id == data.role_id).first()
    if not role:
        raise ValueError(f"Роль с id={data.role_id} не найдена")
    if db.query(Profile).filter(Profile.email == data.email).first():
        raise ValueError("Пользователь с таким email уже существует")
    db_profile = Profile(
        email=data.email,
        hashed_password=get_password_hash(data.password),
        last_name=data.last_name,
        first_name=data.first_name,
        middle_name=data.middle_name,
        role_id=role.id,
        is_active=True,
    )
    db.add(db_profile)
    db.commit()
    db.refresh(db_profile)
    return db_profile


def get_profiles(db: Session):
    return db.query(Profile).all()


def get_profile_by_id(db: Session, profile_id: int):
    return db.query(Profile).filter(Profile.id == profile_id).first()


def delete_profile(db: Session, profile_id: int):
    profile = db.query(Profile).filter(Profile.id == profile_id).first()
    if profile:
        db.delete(profile)
        db.commit()
    return profile


ALLOWED_UPDATE_FIELDS = {"last_name", "first_name", "middle_name", "is_active"}


def update_profile(db: Session, profile_id: int, update_data: dict):
    profile = db.query(Profile).filter(Profile.id == profile_id).first()
    if not profile:
        return None
    for key, value in update_data.items():
        if key in ALLOWED_UPDATE_FIELDS:
            setattr(profile, key, value)
    db.commit()
    db.refresh(profile)
    return profile