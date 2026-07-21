from datetime import datetime, timedelta
from typing import List, Optional

from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_

from database import get_db
from models import Telemetry
from schemas import (
    TelemetryCreate, TelemetryResponse,
    TelemetryStatsResponse
)

router = APIRouter(prefix="/telemetry", tags=["Telemetry"])


@router.post("", response_model=TelemetryResponse, status_code=201)
async def save_telemetry(
    data: TelemetryCreate,
    db: AsyncSession = Depends(get_db)
):
    """Сохранение нового показания телеметрии"""
    telemetry = Telemetry(
        sensor_id=data.sensor_id,
        value=data.value,
        status=data.status,
        time=data.time or datetime.utcnow()
    )

    db.add(telemetry)
    await db.commit()
    await db.refresh(telemetry)

    return telemetry


@router.get("/{sensor_id}", response_model=List[TelemetryResponse])
async def get_telemetry(
    sensor_id: int,
    limit: int = Query(10, ge=1, le=100, description="Количество записей"),
    from_time: Optional[datetime] = Query(None, description="Начало периода"),
    to_time: Optional[datetime] = Query(None, description="Конец периода"),
    db: AsyncSession = Depends(get_db)
):
    """
    Получение истории показаний датчика.
    
    - limit: количество записей (по умолчанию 10, макс 100)
    - from_time: начало периода (ISO 8601)
    - to_time: конец периода (ISO 8601)
    """
    query = select(Telemetry).where(Telemetry.sensor_id == sensor_id)

    if from_time:
        query = query.where(Telemetry.time >= from_time)
    if to_time:
        query = query.where(Telemetry.time <= to_time)

    query = query.order_by(Telemetry.time.desc()).limit(limit)

    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{sensor_id}/latest", response_model=TelemetryResponse)
async def get_latest_telemetry(
    sensor_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Получение последнего показания датчика"""
    query = (
        select(Telemetry)
        .where(Telemetry.sensor_id == sensor_id)
        .order_by(Telemetry.time.desc())
        .limit(1)
    )
    result = await db.execute(query)
    telemetry = result.scalar_one_or_none()

    if not telemetry:
        raise HTTPException(
            status_code=404,
            detail=f"No telemetry found for sensor {sensor_id}"
        )

    return telemetry


# routes/telemetry.py (фрагмент)

@router.get("/{sensor_id}/stats")
async def get_stats(
    sensor_id: int,
    period_hours: int = Query(24, ge=1, le=720),
    db: AsyncSession = Depends(get_db)
):
    """Получение статистики (считается на лету)"""
    cutoff = datetime.utcnow() - timedelta(hours=period_hours)

    query = select(
        func.min(Telemetry.value).label("min"),
        func.max(Telemetry.value).label("max"),
        func.avg(Telemetry.value).label("avg"),
        func.count(Telemetry.time).label("count")
    ).where(
        and_(
            Telemetry.sensor_id == sensor_id,
            Telemetry.time >= cutoff
        )
    )

    result = await db.execute(query)
    stats = result.one()

    return {
        "sensor_id": sensor_id,
        "period": f"{period_hours}h",
        "min": float(stats.min) if stats.min else 0,
        "max": float(stats.max) if stats.max else 0,
        "avg": float(stats.avg) if stats.avg else 0,
        "count": stats.count or 0
    }


@router.get("/dashboard/{sensor_id}", response_model=TelemetryStatsResponse)
async def get_dashboard(
    sensor_id: int,
    period_hours: int = Query(24, ge=1, le=720),
    db: AsyncSession = Depends(get_db)
):
    """
    Получение агрегированных данных для дашборда.
    Использует предварительно вычисленные агрегации (continuous aggregates).
    """
    cutoff = datetime.utcnow() - timedelta(hours=period_hours)

    query = select(
        func.min(Telemetry.value).label("min"),
        func.max(Telemetry.value).label("max"),
        func.avg(Telemetry.value).label("avg"),
        func.count(Telemetry.id).label("count")
    ).where(
        and_(
            Telemetry.sensor_id == sensor_id,
            Telemetry.time >= cutoff
        )
    )

    result = await db.execute(query)
    stats = result.one()

    if stats.count == 0:
        raise HTTPException(
            status_code=404,
            detail=f"No data found for sensor {sensor_id}"
        )

    return TelemetryStatsResponse(
        sensor_id=sensor_id,
        period=f"{period_hours}h",
        min=float(stats.min) if stats.min else 0,
        max=float(stats.max) if stats.max else 0,
        avg=float(stats.avg) if stats.avg else 0,
        count=stats.count or 0
    )


@router.delete("/{sensor_id}")
async def delete_telemetry(
    sensor_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Удаление всех данных по датчику"""
    query = select(Telemetry).where(Telemetry.sensor_id == sensor_id)
    result = await db.execute(query)
    telemetry = result.scalars().all()

    if not telemetry:
        raise HTTPException(
            status_code=404,
            detail=f"No telemetry found for sensor {sensor_id}"
        )

    for item in telemetry:
        await db.delete(item)
    await db.commit()

    return {"message": f"Deleted {len(telemetry)} records for sensor {sensor_id}"}