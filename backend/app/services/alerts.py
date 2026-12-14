from datetime import datetime, timedelta, timezone
import requests
from backend.app.config import ALERT_COOLDOWN_MINUTES, ALERT_THRESHOLD, WEBHOOK_URL
from backend.app.models import Alert

def create_alert_if_needed(db, machine_id, probability):
    if probability < ALERT_THRESHOLD:
        return None
    cutoff = datetime.now(timezone.utc) - timedelta(minutes=ALERT_COOLDOWN_MINUTES)
    existing = (db.query(Alert).filter(
        Alert.machine_id == machine_id, Alert.created_at >= cutoff
    ).first())
    if existing:
        return None
    message = (f"Predictive maintenance warning: {machine_id} has "
               f"{probability:.1%} estimated failure probability within 24 hours.")
    alert = Alert(machine_id=machine_id, failure_probability=probability,
                  threshold=ALERT_THRESHOLD, message=message)
    db.add(alert)
    db.commit()
    db.refresh(alert)
    if WEBHOOK_URL:
        try:
            requests.post(WEBHOOK_URL, json={
                "event": "predictive_maintenance_alert", "machine_id": machine_id,
                "failure_probability": probability, "threshold": ALERT_THRESHOLD,
                "message": message, "alert_id": alert.id
            }, timeout=5)
        except requests.RequestException:
            pass
    return alert
