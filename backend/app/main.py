from fastapi import FastAPI
from backend.app.database import Base, engine
from backend.app.routers.monitoring import router

app = FastAPI(title="Predictive Maintenance API",
              description="Sensor ingestion, 24-hour failure-risk prediction and alerts.",
              version="1.0.0")

@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)

@app.get("/health")
def health():
    return {"status": "ok", "service": "predictive-maintenance-api"}

app.include_router(router)
