from typing import Optional, List, Dict, Any
from datetime import datetime

from pydantic import BaseModel


class DeviceCreate(BaseModel):
    user_id: int
    device_uid: str
    device_type: Optional[str] = None
    manufacturer: Optional[str] = None
    model: Optional[str] = None
    capabilities: List[str] = []
    telemetry_schema: Optional[Dict[str, Any]] = None
    integration_device_id: Optional[int] = None
    status: str = "pending"
    name: Optional[str] = None
    room_id: Optional[str] = None


class DeviceUpdate(BaseModel):
    name: Optional[str] = None
    room_id: Optional[str] = None
    status: Optional[str] = None


class DeviceResponse(BaseModel):
    id: int
    user_id: int
    room_id: Optional[str] = None
    name: Optional[str] = None
    device_uid: str
    device_type: Optional[str] = None
    manufacturer: Optional[str] = None
    model: Optional[str] = None
    capabilities: List[str] = []
    telemetry_schema: Optional[Dict[str, Any]] = None
    integration_device_id: Optional[int] = None
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DeviceCheckResponse(BaseModel):
    room_id: str
    has_devices: bool
    device_count: int
    devices: List[Dict[str, Any]]
