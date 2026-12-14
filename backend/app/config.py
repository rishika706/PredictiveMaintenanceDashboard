import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./maintenance.db")
MODEL_PATH = os.getenv("MODEL_PATH", "models/failure_model.joblib")
ALERT_THRESHOLD = float(os.getenv("ALERT_THRESHOLD", "0.70"))
ALERT_COOLDOWN_MINUTES = int(os.getenv("ALERT_COOLDOWN_MINUTES", "30"))
WEBHOOK_URL = os.getenv("WEBHOOK_URL", "").strip()
SENSOR_FEATURES = ["temperature_c", "vibration_mms", "pressure_bar", "rpm", "current_a"]
