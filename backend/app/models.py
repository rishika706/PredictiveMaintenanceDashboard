from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String, JSON, Index
from sqlalchemy.sql import func
from backend.app.database import Base

class SensorReading(Base):
    __tablename__ = "sensor_readings"
    id = Column(Integer, primary_key=True, index=True)
    machine_id = Column(String(80), nullable=False, index=True)
    recorded_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    temperature_c = Column(Float, nullable=True)
    vibration_mms = Column(Float, nullable=True)
    pressure_bar = Column(Float, nullable=True)
    rpm = Column(Float, nullable=True)
    current_a = Column(Float, nullable=True)
    failure_probability = Column(Float, nullable=False)
    predicted_failure = Column(Boolean, nullable=False)
    drift_flag = Column(Boolean, default=False, nullable=False)
    quality_flags = Column(JSON, default=list, nullable=False)

class Alert(Base):
    __tablename__ = "alerts"
    id = Column(Integer, primary_key=True, index=True)
    machine_id = Column(String(80), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    failure_probability = Column(Float, nullable=False)
    threshold = Column(Float, nullable=False)
    message = Column(String(500), nullable=False)
    status = Column(String(30), default="OPEN", nullable=False)

Index("ix_sensor_machine_time", SensorReading.machine_id, SensorReading.recorded_at)
