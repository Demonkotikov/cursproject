from typing import Optional
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.controllers import report_controller
from app.core.dependencies import require_role
from app.models.profile import Profile

router = APIRouter(prefix="/reports", tags=["Отчётность"])


@router.get("/olympiads.xlsx", summary="Отчёт по олимпиадам (Excel)")
async def olympiads_report_excel(
    year: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db),
    _: Profile = Depends(require_role("admin", "teacher")),
):
    olympiads = await report_controller.get_olympiads_data(db, year=year)
    buffer = report_controller.build_olympiads_excel(olympiads)
    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="olympiads.xlsx"'},
    )


@router.get("/olympiads.docx", summary="Отчёт по олимпиадам (Word)")
async def olympiads_report_word(
    year: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db),
    _: Profile = Depends(require_role("admin", "teacher")),
):
    olympiads = await report_controller.get_olympiads_data(db, year=year)
    buffer = report_controller.build_olympiads_word(olympiads)
    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": 'attachment; filename="olympiads.docx"'},
    )


@router.get("/participations.xlsx", summary="Отчёт по участиям (Excel)")
async def participations_report_excel(
    olympiad_id: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db),
    _: Profile = Depends(require_role("admin", "teacher")),
):
    participations = await report_controller.get_participations_data(db, olympiad_id=olympiad_id)
    buffer = report_controller.build_participations_excel(participations)
    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="participations.xlsx"'},
    )