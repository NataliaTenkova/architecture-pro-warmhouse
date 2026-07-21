from datetime import datetime

from sqlalchemy import Column, Integer, Float, String, DateTime

from database import Base


class Telemetry(Base):
    __tablename__ = "telemetry"

    time = Column(DateTime, primary_key=True, default=datetime.utcnow)
    sensor_id = Column(Integer, nullable=False)
    value = Column(Float, nullable=False)
    status = Column(String(50), nullable=True)
