from fastapi import FastAPI
from contextlib import asynccontextmanager
from prometheus_client import make_asgi_app, Gauge
import uvicorn
import random
from consul_client import register_to_consul, deregister_from_consul

SERVICE_NAME = "gestion_agua"
SERVICE_PORT = 5003

# Métrica: Presión del agua (Gauge porque sube y baja)
WATER_PRESSURE = Gauge('water_pressure_bar', 'Presion actual del agua en tuberias')


@asynccontextmanager
async def lifespan(app: FastAPI):
    register_to_consul(SERVICE_NAME, SERVICE_PORT)
    yield
    deregister_from_consul(f"{SERVICE_NAME}-{SERVICE_PORT}")


app = FastAPI(title="Wakanda Water Service", lifespan=lifespan)
app.mount("/metrics", make_asgi_app())


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/water/pressure")
def get_water_pressure():
    # Simulamos presión en bares (normal entre 2 y 5)
    pressure = random.uniform(1.5, 6.0)
    WATER_PRESSURE.set(pressure)

    alert = False
    if pressure < 2.0 or pressure > 5.5:
        alert = True

    return {
        "system_status": "ALERT" if alert else "NORMAL",
        "pressure_bar": round(pressure, 2),
        "leak_detected": alert
    }


@app.post("/water/leak_alert")
def report_leak(location: dict):
    # Endpoint para reportar fugas
    return {"status": "dispatched", "location": location, "priority": "HIGH"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=SERVICE_PORT)