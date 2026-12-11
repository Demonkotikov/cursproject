from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.participation import Participation
from app.models.profile import Profile
from app.models.olympiad import Olympiad


async def register_student(db: AsyncSession, student_id: int, olympiad_id: int):
    result = await db.execute(select(Profile).where(Profile.id == student_id))
    student = result.scalar_one_or_none()
    if not student:
        raise ValueError("Студент не найден")

    result = await db.execute(select(Olympiad).where(Olympiad.id == olympiad_id))
    olympiad = result.scalar_one_or_none()
    if not olympiad:
        raise ValueError("Олимпиада не найдена")

    result = await db.execute(
        select(Participation).where(
            Participation.student_id == student_id,
            Participation.olympiad_id == olympiad_id,
        )
    )
    if result.scalar_one_or_none():
        raise ValueError("Вы уже записаны на эту олимпиаду")

    db_p = Participation(
        student_id=student_id,
        olympiad_id=olympiad_id,
        status="registered",
    )
    db.add(db_p)
    await db.commit()
    await db.refresh(db_p)
    return db_p


async def get_participations(db: AsyncSession):
    result = await db.execute(select(Participation))
    return list(result.scalars().all())


async def get_my_participations(db: AsyncSession, student_id: int):
    result = await db.execute(
        select(Participation).where(Participation.student_id == student_id)
    )
    return list(result.scalars().all())


async def delete_participation(db: AsyncSession, participation_id: int):
    result = await db.execute(
        select(Participation).where(Participation.id == participation_id)
    )
    p = result.scalar_one_or_none()
    if p:
        await db.delete(p)
        await db.commit()
    return p