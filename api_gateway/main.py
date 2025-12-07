import httpx
from fastapi import FastAPI, HTTPException, Request
import requests
import os
import uvicorn
import time
from typing import Dict

app = FastAPI(title="Wakanda Smart City Gateway")

CONSUL_HOST = os.getenv("CONSUL_HOST", "localhost")
CONSUL_PORT = 8500

DEFAULT_PORTS = {
    "gestion_trafico": 5001,
    "gestion_energia": 5002,
    "gestion_agua": 5003,
    "gestion_residuos": 5004,
    "seguridad_vigilancia": 5005
}


# --- IMPLEMENTACIÓN PROPIA DE CIRCUIT BREAKER (Para evitar el error de pybreaker) ---
class SimpleCircuitBreaker:
    def __init__(self, failure_threshold=3, recovery_timeout=10):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.failures: Dict[str, int] = {}
        self.last_failure_time: Dict[str, float] = {}
        self.state: Dict[str, str] = {}  # "CLOSED" (Bien), "OPEN" (Roto)

    def is_open(self, service_name):
        """Verifica si el circuito está abierto (No debemos llamar)"""
        state = self.state.get(service_name, "CLOSED")
        if state == "OPEN":
            # Si ha pasado el tiempo de recuperación, intentamos cerrarlo (HALF-OPEN)
            elapsed = time.time() - self.last_failure_time.get(service_name, 0)
            if elapsed > self.recovery_timeout:
                print(f"🔄 [Circuit Breaker] Reintentando conexión con {service_name}...")
                return False  # Permitimos pasar para probar
            return True  # Sigue roto
        return False

    def record_failure(self, service_name):
        """Registra un fallo"""
        self.failures[service_name] = self.failures.get(service_name, 0) + 1
        print(
            f"⚠️ [Circuit Breaker] Fallo detectado en {service_name}. ({self.failures[service_name]}/{self.failure_threshold})")

        if self.failures[service_name] >= self.failure_threshold:
            self.state[service_name] = "OPEN"
            self.last_failure_time[service_name] = time.time()
            print(
                f"⛔ [Circuit Breaker] Circuito ABIERTO para {service_name}. Se bloquearán peticiones por {self.recovery_timeout}s.")

    def record_success(self, service_name):
        """Registra un éxito y resetea contadores"""
        if self.failures.get(service_name, 0) > 0:
            print(f"✅ [Circuit Breaker] Conexión recuperada con {service_name}.")
            self.failures[service_name] = 0
            self.state[service_name] = "CLOSED"


# Instanciamos nuestro Circuit Breaker
breaker = SimpleCircuitBreaker()


def get_service_url(service_name):
    """
    Pregunta a Consul dónde está un servicio.
    Si Consul falla, devuelve la dirección local por defecto.
    """
    try:
        resp = requests.get(f"http://{CONSUL_HOST}:{CONSUL_PORT}/v1/catalog/service/{service_name}", timeout=0.2)
        services = resp.json()
        if services:
            address = services[0]['ServiceAddress']
            port = services[0]['ServicePort']
            if address == "127.0.0.1" and os.getenv("DOCKER_ENV"):
                return f"http://{service_name}:{port}"
            return f"http://{address}:{port}"
    except Exception:
        pass

    # Fallback forzando 127.0.0.1 para Mac
    return f"http://127.0.0.1:{DEFAULT_PORTS.get(service_name)}"


async def forward_request(service_name: str, path: str, method: str, payload=None):
    """
    Función genérica para reenviar peticiones con Circuit Breaker Manual
    """
    # 1. Comprobar Circuit Breaker
    if breaker.is_open(service_name):
        raise HTTPException(status_code=503,
                            detail=f"El servicio {service_name} no está disponible temporalmente (Circuit Open).")

    base_url = get_service_url(service_name)
    url = f"{base_url}{path}"

    # print(f"DEBUG: Conectando a {url}") # Descomentar para debug

    async with httpx.AsyncClient() as client:
        try:
            response = await client.request(method=method, url=url, json=payload, timeout=5.0)

            # Si el código es 5xx (error del servidor), lo contamos como fallo
            if response.status_code >= 500:
                breaker.record_failure(service_name)
                raise HTTPException(status_code=response.status_code, detail=response.text)

            # Sitodo va bien:
            breaker.record_success(service_name)
            return response.json()

        except (httpx.RequestError, httpx.TimeoutException) as e:
            # Si hay error de conexión (no responde), registramos fallo
            breaker.record_failure(service_name)
            raise HTTPException(status_code=503, detail=f"Error conectando con {service_name}: {str(e)}")


# --- RUTAS PÚBLICAS ---

@app.get("/")
def index():
    return {"message": "Wakanda API Gateway Activo"}


# 1. TRÁFICO
@app.get("/traffic/status")
async def traffic_status():
    return await forward_request("gestion_trafico", "/traffic/status", "GET")


@app.post("/traffic/adjust")
async def traffic_adjust(request: Request):
    payload = await request.json()
    return await forward_request("gestion_trafico", "/traffic/adjust", "POST", payload)


# 2. ENERGÍA
@app.get("/energy/grid")
async def energy_grid():
    return await forward_request("gestion_energia", "/energy/grid", "GET")


@app.post("/energy/report")
async def energy_report(request: Request):
    payload = await request.json()
    return await forward_request("gestion_energia", "/energy/report", "POST", payload)


# 3. AGUA
@app.get("/water/pressure")
async def water_pressure():
    return await forward_request("gestion_agua", "/water/pressure", "GET")


# 4. RESIDUOS
@app.get("/waste/containers")
async def waste_containers():
    return await forward_request("gestion_residuos", "/waste/containers", "GET")


# 5. SEGURIDAD
@app.get("/security/events")
async def security_events():
    return await forward_request("seguridad_vigilancia", "/security/events", "GET")


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)