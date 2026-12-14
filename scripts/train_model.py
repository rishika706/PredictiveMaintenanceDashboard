import os
from backend.app.ml import train_and_save

metrics = train_and_save(
    os.getenv("MODEL_PATH", "models/failure_model.joblib"),
    os.getenv("HISTORY_PATH", "data/historical/sensor_history.csv")
)
print("Model trained. Evaluation:", metrics)
