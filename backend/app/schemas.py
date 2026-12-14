from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict

class SensorInput(BaseModel):
    machine_id: str = Field(default="PUMP-01", min_length=1, max_length=80)
    temperature_c: Optional[float] = None
    vibration_mms: Optional[float] = None
    pressure_bar: Optional[float] = None
    rpm: Optional[float] = None
    current_a: Optional[float] = None
    recorded_at: Optional[datetime] = None

class SensorResult(BaseModel):
    id: int
    machine_id: str
    failure_probability: float
    predicted_failure: bool
    alert_created: bool
    drift_flag: bool
    quality_flags: list[str]

class ReadingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    machine_id: str
    recorded_at: datetime
    temperature_c: Optional[float]
    vibration_mms: Optional[float]
    pressure_bar: Optional[float]
    rpm: Optional[float]
    current_a: Optional[float]
    failure_probability: float
    predicted_failure: bool
    drift_flag: bool
    quality_flags: list[str]

class AlertOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    machine_id: str
    created_at: datetime
    failure_probability: float
    threshold: float
    message: str
    status: str
