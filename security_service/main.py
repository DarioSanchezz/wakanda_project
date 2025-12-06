from fastapi import FastAPI
from contextlib import asynccontextmanager
from prometheus_client import make_asgi_app
import uvicorn
import uuid
from datetime import datetime
from consul_client import register_to_consul, deregister_from_consul

SERVICE_NAME = "seguridad_vigilancia"
SERVICE_PORT = 5005

@asynccontextmanager
async def lifespan(app: FastAPI):
    register_to_consul(SERVICE_NAME, SERVICE_PORT)
    yield
    deregister_from_consul(f"{SERVICE_NAME}-{SERVICE_PORT}")

app = FastAPI(title="Wakanda Security Service", lifespan=lifespan)
app.mount("/metrics", make_asgi_app())

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/security/alert")
def create_alert(alert_data: dict):
    # Generar una alerta de seguridad
    alert_id = str(uuid.uuid4())
    return {
        "id": alert_id,
        "status": "processed",
        "severity": alert_data.get("severity", "low"),
        "timestamp": datetime.now().isoformat()
    }

@app.get("/security/events")
def get_recent_events():
    # Listar eventos recientes
    return {
        "active_events": 2,
        "events": [
            {"type": "motion_detected", "location": "Sector 4", "time": "10:00 AM"},
            {"type": "unauthorized_access", "location": "Sector 9", "time": "10:05 AM"}
        ]
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=SERVICE_PORT)