from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager
from prometheus_client import make_asgi_app, Counter, Gauge
import uvicorn
import random
import time

# Importamos el cliente que acabas de copiar
from consul_client import register_to_consul, deregister_from_consul

# --- Configuración Específica de Energía ---
SERVICE_NAME = "gestion_energia"
SERVICE_PORT = 5002  # Nota: Este puerto es diferente al de tráfico (5001)

# --- Métricas de Observabilidad (Punto 26 del documento) ---
# Gauge: Para valores que suben y bajan (como la carga eléctrica)
ENERGY_CONSUMPTION = Gauge('energy_consumption_kwh', 'Consumo actual de la red')
# Counter: Para contar cosas que siempre suman (como número de reportes recibidos)
REPORT_COUNTER = Counter('energy_reports_total', 'Total de reportes de consumo recibidos')


# --- Ciclo de Vida ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Al arrancar, nos registramos como "gestion_energia"
    register_to_consul(SERVICE_NAME, SERVICE_PORT)
    yield
    # Al cerrar, nos borramos
    deregister_from_consul(f"{SERVICE_NAME}-{SERVICE_PORT}")


app = FastAPI(title="Wakanda Energy Service", lifespan=lifespan)

# Activamos el endpoint /metrics para Prometheus
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)


# --- Endpoints (Puntos 39 y 40 del documento) ---

@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/energy/grid")
def get_grid_status():
    """ Devuelve el estado del Smart Grid """
    # Simulamos una carga aleatoria entre 40% y 95%
    load = random.uniform(40.0, 95.0)

    # Actualizamos la métrica para que Grafana la vea luego
    ENERGY_CONSUMPTION.set(load)

    status = "STABLE"
    if load > 90:
        status = "CRITICAL_OVERLOAD"
    elif load > 75:
        status = "HIGH_DEMAND"

    return {
        "grid_id": "WAKANDA-MAIN-GRID",
        "timestamp": time.time(),
        "load_percentage": round(load, 2),
        "status": status,
        "renewable_contribution": "65%"
    }


@app.post("/energy/report")
def report_consumption(data: dict):
    """ Recibe reportes de medidores inteligentes """
    # Validamos que lleguen los datos correctos
    if "meter_id" not in data or "kwh" not in data:
        raise HTTPException(status_code=400, detail="Datos incompletos: faltan meter_id o kwh")

    # Contamos este reporte
    REPORT_COUNTER.inc()

    return {
        "status": "received",
        "meter_id": data["meter_id"],
        "message": "Consumo registrado correctamente"
    }


if __name__ == "__main__":
    # Arrancamos en el puerto 5002
    uvicorn.run(app, host="0.0.0.0", port=SERVICE_PORT)