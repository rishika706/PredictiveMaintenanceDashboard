from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score, classification_report, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from backend.app.config import SENSOR_FEATURES

def generate_historical_data(rows=12000, seed=42):
    rng = np.random.default_rng(seed)
    temperature = rng.normal(68, 12, rows).clip(25, 125)
    vibration = rng.lognormal(np.log(3.0), 0.48, rows).clip(0.2, 18)
    pressure = rng.normal(6.2, 1.0, rows).clip(1.0, 12)
    rpm = rng.normal(1750, 240, rows).clip(500, 3000)
    current = rng.normal(18, 4.5, rows).clip(2, 45)
    score = (0.055*np.maximum(temperature-75, 0)
             + 0.42*np.maximum(vibration-3.5, 0)
             + 0.32*np.maximum(4.8-pressure, 0)
             + 0.025*np.maximum(current-22, 0)
             + 0.0015*np.abs(rpm-1750) - 1.5)
    risk = 1 / (1 + np.exp(-score))
    labels = (rng.random(rows) < risk).astype(int)
    return pd.DataFrame({
        "temperature_c": temperature, "vibration_mms": vibration,
        "pressure_bar": pressure, "rpm": rpm, "current_a": current,
        "failure_within_24h": labels
    })

def train_and_save(model_path, history_path, rows=12000):
    df = generate_historical_data(rows)
    Path(history_path).parent.mkdir(parents=True, exist_ok=True)
    Path(model_path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(history_path, index=False)
    X, y = df[SENSOR_FEATURES], df["failure_within_24h"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    model = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("classifier", RandomForestClassifier(
            n_estimators=180, max_depth=12, min_samples_leaf=3,
            class_weight="balanced", random_state=42, n_jobs=-1
        ))
    ])
    model.fit(X_train, y_train)
    probs = model.predict_proba(X_test)[:, 1]
    pred = (probs >= 0.5).astype(int)
    metrics = {
        "accuracy": float(accuracy_score(y_test, pred)),
        "roc_auc": float(roc_auc_score(y_test, probs)),
        "classification_report": classification_report(y_test, pred, zero_division=0),
        "training_rows": int(len(X_train)), "test_rows": int(len(X_test)),
        "label_source": "synthetic demonstration data"
    }
    joblib.dump({"model": model, "metrics": metrics, "features": SENSOR_FEATURES}, model_path)
    return metrics
