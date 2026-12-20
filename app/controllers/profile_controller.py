from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.profile import Profile
from app.models.role import Role
from app.shemas.profile_schema import ProfileCreate, ProfileAdminCreate
from app.core.security import get_password_hash


async def create_student(db: AsyncSession, data: ProfileCreate) -> Profile:
    """Публичная регистрация студента (роль student)."""
    result = await db.execute(select(Role).where(Role.name == "student"))
    student_role = result.scalar_one_or_none()
    if not student_role:
        raise ValueError("Роль 'student' не найдена в БД")

    result = await db.execute(select(Profile).where(Profile.email == data.email))
    if result.scalar_one_or_none():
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
    await db.commit()
    await db.refresh(db_profile)
    return db_profile


async def create_profile_admin(db: AsyncSession, data: ProfileAdminCreate) -> Profile:
    result = await db.execute(select(Role).where(Role.id == data.role_id))
    role = result.scalar_one_or_none()
    if not role:
        raise ValueError(f"Роль с id={data.role_id} не найдена")

    result = await db.execute(select(Profile).where(Profile.email == data.email))
    if result.scalar_one_or_none():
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
    await db.commit()
    await db.refresh(db_profile)
    return db_profile


async def get_profiles(db: AsyncSession):
    result = await db.execute(select(Profile))
    return list(result.scalars().all())


async def get_profile_by_id(db: AsyncSession, profile_id: int):
    result = await db.execute(select(Profile).where(Profile.id == profile_id))
    return result.scalar_one_or_none()


async def delete_profile(db: AsyncSession, profile_id: int):
    result = await db.execute(select(Profile).where(Profile.id == profile_id))
    profile = result.scalar_one_or_none()
    if profile:
        await db.delete(profile)
        await db.commit()
    return profile


ALLOWED_UPDATE_FIELDS = {"last_name", "first_name", "middle_name", "is_active"}


async def update_profile(db: AsyncSession, profile_id: int, update_data: dict):
    result = await db.execute(select(Profile).where(Profile.id == profile_id))
    profile = result.scalar_one_or_none()
    if not profile:
        return None
    for key, value in update_data.items():
        if key in ALLOWED_UPDATE_FIELDS:
            setattr(profile, key, value)
    await db.commit()
    await db.refresh(profile)
    return profile