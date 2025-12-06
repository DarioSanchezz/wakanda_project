from fastapi import FastAPI
from contextlib import asynccontextmanager
from prometheus_client import make_asgi_app
import uvicorn
import random
from consul_client import register_to_consul, deregister_from_consul

SERVICE_NAME = "gestion_residuos"
SERVICE_PORT = 5004

@asynccontextmanager
async def lifespan(app: FastAPI):
    register_to_consul(SERVICE_NAME, SERVICE_PORT)
    yield
    deregister_from_consul(f"{SERVICE_NAME}-{SERVICE_PORT}")

app = FastAPI(title="Wakanda Waste Service", lifespan=lifespan)
app.mount("/metrics", make_asgi_app())

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.get("/waste/containers")
def get_containers_status():
    # Simula estado de 5 contenedores
    containers = []
    for i in range(1, 6):
        fill_level = random.randint(0, 100)
        containers.append({
            "id": f"C-{i:03d}",
            "fill_percent": fill_level,
            "needs_pickup": fill_level > 80
        })
    return {"zone": "Downtown", "containers": containers}

@app.post("/waste/request_pickup")
def request_pickup(container_id: str):
    # Solicitar recogida manual
    return {"status": "scheduled", "container_id": container_id, "estimated_arrival": "20 mins"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=SERVICE_PORT)