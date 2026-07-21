from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class TelemetryCreate(BaseModel):
    sensor_id: int
    value: float
    status: str = "active"
    time: Optional[datetime] = None


class TelemetryResponse(BaseModel):
    time: datetime
    sensor_id: int
    value: float
    status: str

    class Config:
        from_attributes = True


class TelemetryStatsResponse(BaseModel):
    sensor_id: int
    period: str
    min: float
    max: float
    avg: float
    count: int
