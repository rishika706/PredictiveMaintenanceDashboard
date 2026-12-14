from statistics import median
from backend.app.models import SensorReading

RANGES = {
    "temperature_c": (0, 150), "vibration_mms": (0, 25),
    "pressure_bar": (0, 20), "rpm": (0, 5000), "current_a": (0, 100)
}

def inspect_payload(values):
    flags = []
    for name, value in values.items():
        if value is None:
            flags.append(f"MISSING:{name}")
        elif not RANGES[name][0] <= value <= RANGES[name][1]:
            flags.append(f"OUT_OF_RANGE:{name}")
    return flags

def detect_drift(db, machine_id, values):
    recent = (db.query(SensorReading).filter(SensorReading.machine_id == machine_id)
              .order_by(SensorReading.id.desc()).limit(50).all())
    if len(recent) < 20:
        return False
    for name, value in values.items():
        baseline = [getattr(row, name) for row in recent if getattr(row, name) is not None]
        if value is not None and len(baseline) >= 15:
            center = median(baseline)
            if abs(value-center) > max(abs(center)*0.35, 2.0):
                return True
    return False
