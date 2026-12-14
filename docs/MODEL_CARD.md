# Model Card

- Algorithm: RandomForestClassifier in a scikit-learn Pipeline.
- Task: binary classification, possible failure within the next 24 hours.
- Inputs: temperature (°C), vibration (mm/s), pressure (bar), RPM, current (A).
- Missing values: median imputation fitted on training data.
- Data: generated synthetic examples from `backend/app/ml.py`.
- Intended use: educational demonstration.
- Not intended for operational maintenance decisions without real data, independent validation, calibration, and engineering review.
- Training script prints held-out accuracy, ROC-AUC, and classification report. These scores do not represent industrial performance.
