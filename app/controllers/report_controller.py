from io import BytesIO
from typing import Optional
from datetime import date

from docx import Document
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.olympiad import Olympiad
from app.models.participation import Participation


async def get_olympiads_data(db: AsyncSession, year: Optional[int] = None):
    query = select(Olympiad)
    if year is not None:
        query = query.where(
            Olympiad.start_date >= date(year, 1, 1),
            Olympiad.start_date <= date(year, 12, 31),
        )
    result = await db.execute(query.order_by(Olympiad.start_date))
    return list(result.scalars().all())


async def get_participations_data(db: AsyncSession, olympiad_id: Optional[int] = None):
    query = select(Participation)
    if olympiad_id is not None:
        query = query.where(Participation.olympiad_id == olympiad_id)
    result = await db.execute(query)
    return list(result.scalars().all())


def build_olympiads_excel(olympiads: list[Olympiad]) -> BytesIO:
    wb = Workbook()
    ws = wb.active
    ws.title = "Олимпиады"
    ws.append(["ID", "Название", "Описание", "Дата начала", "Дата окончания", "Ответственный (ID)"])
    for cell in ws[1]:
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal="center")
    for o in olympiads:
        ws.append([
            o.id, o.title, o.description or "",
            o.start_date.isoformat() if o.start_date else "",
            o.end_date.isoformat() if o.end_date else "",
            o.responsible_teacher_id or "",
        ])
    for col, width in zip("ABCDEF", [8, 30, 40, 14, 14, 18]):
        ws.column_dimensions[col].width = width
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer


def build_olympiads_word(olympiads: list[Olympiad]) -> BytesIO:
    doc = Document()
    doc.add_heading("Отчёт по олимпиадам", level=1)
    doc.add_paragraph(f"Всего олимпиад: {len(olympiads)}")
    table = doc.add_table(rows=1, cols=5)
    table.style = "Light Grid Accent 1"
    hdr = table.rows[0].cells
    hdr[0].text, hdr[1].text, hdr[2].text, hdr[3].text, hdr[4].text = (
        "№", "Название", "Дата начала", "Дата окончания", "Ответственный"
    )
    for i, o in enumerate(olympiads, 1):
        row = table.add_row().cells
        row[0].text = str(i)
        row[1].text = o.title or ""
        row[2].text = o.start_date.isoformat() if o.start_date else ""
        row[3].text = o.end_date.isoformat() if o.end_date else ""
        row[4].text = str(o.responsible_teacher_id) if o.responsible_teacher_id else "—"
    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer


def build_participations_excel(participations: list[Participation]) -> BytesIO:
    wb = Workbook()
    ws = wb.active
    ws.title = "Участия"
    ws.append(["ID", "Студент (ID)", "Олимпиада (ID)", "Статус", "Место", "Баллы"])
    for cell in ws[1]:
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal="center")
    for p in participations:
        ws.append([
            p.id, p.student_id, p.olympiad_id,
            p.status or "", p.result_place or "", p.score or "",
        ])
    for col, width in zip("ABCDEF", [8, 14, 16, 16, 10, 10]):
        ws.column_dimensions[col].width = width
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer