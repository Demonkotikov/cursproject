from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from app.db.session import get_db
from app.controllers import olympiad_controller
from app.shemas.olympiad_schema import (
    OlympiadCreate,
    OlympiadUpdate,
    OlympiadResponse,
)
from app.core.dependencies import get_current_admin
from app.models.profile import Profile

router = APIRouter(prefix="/olympiads", tags=["Олимпиады"])


@router.get("/", response_model=list[OlympiadResponse],
            summary="Список олимпиад (публично)")
async def read_olympiads(
    year: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
):
    return await olympiad_controller.get_olympiads(db, year=year)


@router.get("/{olympiad_id}", response_model=OlympiadResponse,
            summary="Олимпиада по id (публично)")
async def read_olympiad(olympiad_id: int, db: AsyncSession = Depends(get_db)):
    olympiad = await olympiad_controller.get_olympiad_by_id(db, olympiad_id)
    if not olympiad:
        raise HTTPException(status_code=404, detail="Олимпиада не найдена")
    return olympiad


@router.post("/", response_model=OlympiadResponse,
             status_code=status.HTTP_201_CREATED,
             summary="Создать олимпиаду (только админ)")
async def create_olympiad(
    olympiad: OlympiadCreate,
    db: AsyncSession = Depends(get_db),
    _: Profile = Depends(get_current_admin),
):
    try:
        return await olympiad_controller.create_olympiad(db, olympiad)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.patch("/{olympiad_id}", response_model=OlympiadResponse,
              summary="Обновить олимпиаду (только админ)")
async def update_olympiad(
    olympiad_id: int,
    update_data: OlympiadUpdate,
    db: AsyncSession = Depends(get_db),
    _: Profile = Depends(get_current_admin),
):
    olympiad = await olympiad_controller.update_olympiad(db, olympiad_id, update_data)
    if not olympiad:
        raise HTTPException(status_code=404, detail="Олимпиада не найдена")
    return olympiad


@router.delete("/{olympiad_id}", status_code=status.HTTP_204_NO_CONTENT,
               summary="Удалить олимпиаду (только админ)")
async def delete_olympiad(
    olympiad_id: int,
    db: AsyncSession = Depends(get_db),
    _: Profile = Depends(get_current_admin),
):
    olympiad = await olympiad_controller.delete_olympiad(db, olympiad_id)
    if not olympiad:
        raise HTTPException(status_code=404, detail="Олимпиада не найдена")
    return None