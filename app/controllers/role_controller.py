from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.role import Role
from app.models.profile import Profile
from app.shemas.role_shema import RoleCreate


async def create_role(db: AsyncSession, role_data: RoleCreate):
    db_role = Role(name=role_data.name)
    db.add(db_role)
    await db.commit()
    await db.refresh(db_role)
    return db_role


async def get_roles(db: AsyncSession):
    result = await db.execute(select(Role))
    return list(result.scalars().all())


async def delete_role(db: AsyncSession, role_id: int):
    result = await db.execute(select(Role).where(Role.id == role_id))
    role = result.scalar_one_or_none()
    if not role:
        return None

    result = await db.execute(
        select(func.count()).select_from(Profile).where(Profile.role_id == role_id)
    )
    profiles_count = result.scalar_one()
    if profiles_count > 0:
        raise ValueError(
            f"Нельзя удалить роль '{role.name}': к ней привязано {profiles_count} пользователей."
        )

    await db.delete(role)
    await db.commit()
    return role


async def update_role(db: AsyncSession, role_id: int, update_data: dict):
    result = await db.execute(select(Role).where(Role.id == role_id))
    role = result.scalar_one_or_none()
    if role:
        for key, value in update_data.items():
            if key == "name":
                setattr(role, key, value)
        await db.commit()
        await db.refresh(role)
    return role