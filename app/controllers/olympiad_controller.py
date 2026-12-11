from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from datetime import date

from app.models.olympiad import Olympiad
from app.shemas.olympiad_schema import OlympiadCreate, OlympiadUpdate


async def create_olympiad(db: AsyncSession, olympiad: OlympiadCreate):
    if olympiad.start_date > olympiad.end_date:
        raise ValueError("Дата начала не может быть позже даты окончания")
    db_olympiad = Olympiad(**olympiad.model_dump())
    db.add(db_olympiad)
    await db.commit()
    await db.refresh(db_olympiad)
    return db_olympiad


async def get_olympiads(db: AsyncSession, year: Optional[int] = None):
    query = select(Olympiad)
    if year is not None:
        query = query.where(
            Olympiad.start_date >= date(year, 1, 1),
            Olympiad.start_date <= date(year, 12, 31),
        )
    result = await db.execute(query)
    return list(result.scalars().all())


async def get_olympiad_by_id(db: AsyncSession, olympiad_id: int):
    result = await db.execute(select(Olympiad).where(Olympiad.id == olympiad_id))
    return result.scalar_one_or_none()


async def delete_olympiad(db: AsyncSession, olympiad_id: int):
    result = await db.execute(select(Olympiad).where(Olympiad.id == olympiad_id))
    olympiad = result.scalar_one_or_none()
    if olympiad:
        await db.delete(olympiad)
        await db.commit()
    return olympiad


async def update_olympiad(db: AsyncSession, olympiad_id: int, update_data):
    result = await db.execute(select(Olympiad).where(Olympiad.id == olympiad_id))
    olympiad = result.scalar_one_or_none()
    if not olympiad:
        return None
    data = update_data.model_dump(exclude_unset=True) if hasattr(update_data, "model_dump") else update_data
    for key, value in data.items():
        setattr(olympiad, key, value)
    await db.commit()
    await db.refresh(olympiad)
    return olympiad