from fastapi import FastAPI
from contextlib import asynccontextmanager
from prometheus_client import make_asgi_app
import uvicorn
import random

# Importamos nuestro cliente de consul
from consul_client import register_to_consul, deregister_from_consul

# --- Configuración del Servicio ---
SERVICE_NAME = "gestion_trafico"
SERVICE_PORT = 5001  # Puerto específico para Tráfico

# --- Ciclo de Vida (Startup/Shutdown) ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. Al iniciar: Registrar en Consul
    register_to_consul(SERVICE_NAME, SERVICE_PORT)
    yield
    # 2. Al apagar: Desregistrar
    deregister_from_consul(f"{SERVICE_NAME}-{SERVICE_PORT}")

# Crear la app
app = FastAPI(title="Wakanda Traffic Service", lifespan=lifespan)

# --- Métricas Prometheus [cite: 26] ---
# Crea un endpoint /metrics automáticamente para Prometheus
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

# --- Endpoints de Negocio [cite: 34] ---

@app.get("/health")
def health_check():
    """Endpoint para que Consul verifique que estamos vivos"""
    return {"status": "ok"}

@app.get("/traffic/status")
def get_traffic_status():
    """Estado de intersecciones (flujo, semáforos) [cite: 35]"""
    # Simulación de datos
    intersections = ["I-10", "I-11", "I-12"]
    return {
        "intersection_id": random.choice(intersections),
        "vehicle_count": random.randint(50, 500),
        "signal_phase": random.choice(["RED", "GREEN", "YELLOW"])
    }

@app.post("/traffic/adjust")
def adjust_traffic_light(adjustment: dict):
    """Solicitar ajuste de tiempos de semáforo [cite: 36]"""
    return {"status": "accepted", "adjustment": adjustment}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=SERVICE_PORT)