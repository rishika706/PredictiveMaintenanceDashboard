from pathlib import Path
from functools import lru_cache
import joblib
import pandas as pd
from backend.app.config import MODEL_PATH, SENSOR_FEATURES

@lru_cache(maxsize=1)
def load_bundle():
    path = Path(MODEL_PATH)
    if not path.exists():
        raise RuntimeError(f"Model not found: {path}. Train the model first.")
    return joblib.load(path)

def predict_failure(values):
    bundle = load_bundle()
    frame = pd.DataFrame([{f: values.get(f) for f in SENSOR_FEATURES}], columns=SENSOR_FEATURES)
    return float(bundle["model"].predict_proba(frame)[0][1])
