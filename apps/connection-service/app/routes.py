from typing import List
from datetime import datetime

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database import get_db
from models import Device
from schemas import (
    DeviceCreate, DeviceUpdate, DeviceResponse, DeviceCheckResponse
)


router = APIRouter(prefix="/devices", tags=["Devices"])


@router.get("", response_model=List[DeviceResponse])
async def get_devices(
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Получение списка устройств пользователя"""
    result = await db.execute(
        select(Device).where(Device.user_id == user_id).order_by(Device.id)
    )
    return result.scalars().all()


@router.get("/{device_id}", response_model=DeviceResponse)
async def get_device(
    device_id: int,
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Получение информации об устройстве"""
    result = await db.execute(
        select(Device).where(Device.id == device_id)
    )
    device = result.scalar_one_or_none()

    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    if device.user_id != user_id:
        raise HTTPException(status_code=403, detail="Device does not belong to user")

    return device


@router.put("/{device_id}", response_model=DeviceResponse)
async def update_device(
    device_id: int,
    data: DeviceUpdate,
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Обновление информации об устройстве"""
    result = await db.execute(
        select(Device).where(Device.id == device_id)
    )
    device = result.scalar_one_or_none()

    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    if device.user_id != user_id:
        raise HTTPException(status_code=403, detail="Device does not belong to user")

    if data.name is not None:
        device.name = data.name
    if data.room_id is not None:
        device.room_id = data.room_id
    if data.status is not None:
        if data.status not in ["active", "inactive", "pending"]:
            raise HTTPException(status_code=400, detail="Invalid status")
        device.status = data.status

    device.updated_at = datetime.utcnow()

    await db.commit()
    await db.refresh(device)

    return device


@router.delete("/{device_id}")
async def delete_device(
    device_id: int,
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Удаление устройства"""
    result = await db.execute(
        select(Device).where(Device.id == device_id)
    )
    device = result.scalar_one_or_none()

    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    if device.user_id != user_id:
        raise HTTPException(status_code=403, detail="Device does not belong to user")

    await db.delete(device)
    await db.commit()

    return {"message": "Device deleted successfully"}


@router.get("/check", response_model=DeviceCheckResponse)
async def check_room_devices(
    room_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Проверка устройств в комнате (для Customer Profile Service)"""
    result = await db.execute(
        select(Device).where(Device.room_id == room_id)
    )
    devices = result.scalars().all()

    return DeviceCheckResponse(
        room_id=room_id,
        has_devices=len(devices) > 0,
        device_count=len(devices),
        devices=[{"id": d.id, "name": d.name or d.device_uid} for d in devices]
    )


@router.post("", response_model=DeviceResponse)
async def create_device(
    data: DeviceCreate,
    db: AsyncSession = Depends(get_db)
):
    # 1. Проверяем, не существует ли уже устройство с таким device_uid
    result = await db.execute(
        select(Device).where(Device.device_uid == data.device_uid)
    )
    existing = result.scalar_one_or_none()

    if existing:
        raise HTTPException(
            status_code=409,
            detail=f"Device with uid '{data.device_uid}' already exists"
        )

    # 2. Создаем устройство
    device = Device(
        user_id=data.user_id,
        device_uid=data.device_uid,
        device_type=data.device_type,
        manufacturer=data.manufacturer,
        model=data.model,
        capabilities=data.capabilities or [],
        telemetry_schema=data.telemetry_schema or {},
        integration_device_id=data.integration_device_id,
        status=data.status or "pending",
        name=data.name,
        room_id=data.room_id
    )

    db.add(device)
    await db.commit()
    await db.refresh(device)

    return device