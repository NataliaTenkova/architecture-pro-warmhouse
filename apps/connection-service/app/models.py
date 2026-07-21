from datetime import datetime

from sqlalchemy import Column, Integer, String, JSON, DateTime

from database import Base


class Device(Base):
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    room_id = Column(String(255), nullable=True)
    name = Column(String(255), nullable=True)
    device_uid = Column(String(255), unique=True, nullable=False)
    device_type = Column(String(50), nullable=True)
    manufacturer = Column(String(100), nullable=True)
    model = Column(String(100), nullable=True)
    capabilities = Column(JSON, nullable=False, default=list)
    telemetry_schema = Column(JSON, nullable=True)
    integration_device_id = Column(Integer, nullable=True)
    status = Column(String(20), nullable=False, default="pending")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)