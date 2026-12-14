# Architecture

1. Simulator emits timestamped readings for three machines.
2. FastAPI validates inputs, flags missing/out-of-range data, predicts risk, and stores readings.
3. Scikit-learn Pipeline median-imputes missing numeric features before Random Forest prediction.
4. Alert service creates an alert when risk >= configured threshold; cooldown reduces duplicate alerts.
5. Streamlit polls the API and displays readings, risk, trends, and alert history.
6. PostgreSQL persists sensor readings and alerts.

The drift check is a simple demo heuristic comparing new values with a recent median. It is not a production drift-monitoring system.
