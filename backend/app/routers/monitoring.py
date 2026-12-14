from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from backend.app.database import get_db
from backend.app.models import Alert, SensorReading
from backend.app.schemas import SensorInput, SensorResult, ReadingOut, AlertOut
from backend.app.services.prediction import predict_failure
from backend.app.services.alerts import create_alert_if_needed
from backend.app.services.monitoring import inspect_payload, detect_drift

router = APIRouter(prefix="/api", tags=["monitoring"])

@router.post("/sensors/ingest", response_model=SensorResult)
def ingest(payload: SensorInput, db: Session = Depends(get_db)):
    values = {k: getattr(payload, k) for k in
              ["temperature_c", "vibration_mms", "pressure_bar", "rpm", "current_a"]}
    flags = inspect_payload(values)
    try:
        probability = predict_failure(values)
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Prediction unavailable: {exc}")
    drift = detect_drift(db, payload.machine_id, values)
    reading = SensorReading(
        machine_id=payload.machine_id,
        recorded_at=payload.recorded_at or datetime.now(timezone.utc),
        **values, failure_probability=probability,
        predicted_failure=probability >= 0.70,
        drift_flag=drift, quality_flags=flags
    )
    db.add(reading)
    db.commit()
    db.refresh(reading)
    alert = create_alert_if_needed(db, payload.machine_id, probability)
    return SensorResult(id=reading.id, machine_id=reading.machine_id,
        failure_probability=probability, predicted_failure=reading.predicted_failure,
        alert_created=alert is not None, drift_flag=drift, quality_flags=flags)

@router.get("/sensors/latest")
def latest(db: Session = Depends(get_db)):
    sub = (db.query(SensorReading.machine_id, SensorReading.id)
           .distinct(SensorReading.machine_id)
           .order_by(SensorReading.machine_id, desc(SensorReading.id)).subquery())
    rows = db.query(SensorReading).join(sub, SensorReading.id == sub.c.id).all()
    return [ReadingOut.model_validate(row) for row in rows]

@router.get("/sensors/history", response_model=list[ReadingOut])
def history(machine_id: str | None = None, limit: int = Query(100, ge=1, le=1000),
            db: Session = Depends(get_db)):
    q = db.query(SensorReading)
    if machine_id:
        q = q.filter(SensorReading.machine_id == machine_id)
    return q.order_by(SensorReading.id.desc()).limit(limit).all()

@router.get("/alerts", response_model=list[AlertOut])
def alerts(limit: int = Query(50, ge=1, le=500), db: Session = Depends(get_db)):
    return db.query(Alert).order_by(Alert.id.desc()).limit(limit).all()

@router.get("/metrics")
def metrics(db: Session = Depends(get_db)):
    latest_row = db.query(SensorReading).order_by(SensorReading.id.desc()).first()
    return {
        "total_readings": db.query(SensorReading).count(),
        "total_alerts": db.query(Alert).count(),
        "latest_failure_probability": latest_row.failure_probability if latest_row else 0,
        "latest_machine_id": latest_row.machine_id if latest_row else None
    }
