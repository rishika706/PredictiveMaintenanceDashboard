import os, random, time
from datetime import datetime, timezone
import requests

API_URL = os.getenv("API_URL", "http://localhost:8000").rstrip("/")
INTERVAL = float(os.getenv("SIMULATOR_INTERVAL_SECONDS", "2"))
MACHINES = ["PUMP-01", "MOTOR-02", "COMPRESSOR-03"]

def reading(machine, step):
    stress = max(0, (step % 180)-110) / 70
    return {
        "machine_id": machine, "recorded_at": datetime.now(timezone.utc).isoformat(),
        "temperature_c": round(random.uniform(58,76)+stress*28, 2),
        "vibration_mms": round(random.uniform(1.5,4.2)+stress*5.5, 2),
        "pressure_bar": round(random.uniform(5.2,7.2)-stress*1.5, 2),
        "rpm": round(random.uniform(1580,1900)+random.uniform(-1,1)*stress*250, 2),
        "current_a": round(random.uniform(14,22)+stress*9, 2)
    }

def main():
    step = 0
    print("Simulated sensor stream started:", API_URL, flush=True)
    while True:
        step += 1
        for machine in MACHINES:
            payload = reading(machine, step)
            if step % 37 == 0:
                payload[random.choice(["temperature_c","vibration_mms","pressure_bar","rpm","current_a"])] = None
            try:
                result = requests.post(API_URL+"/api/sensors/ingest", json=payload, timeout=10)
                result.raise_for_status()
                data = result.json()
                print(f"{machine}: risk={data['failure_probability']:.1%}, alert={data['alert_created']}", flush=True)
            except requests.RequestException as exc:
                print("Ingestion request failed:", exc, flush=True)
        time.sleep(INTERVAL)

if __name__ == "__main__":
    main()
