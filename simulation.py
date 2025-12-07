import time
import requests
import random
from concurrent.futures import ThreadPoolExecutor

# La URL de tu Gateway local
GATEWAY_URL = "http://localhost:8000"

ENDPOINTS = [
    ("/traffic/status", "GET", None),
    ("/energy/grid", "GET", None),
    ("/energy/report", "POST", {"meter_id": "M-500", "kwh": 12.5}),
    ("/water/pressure", "GET", None),
    ("/waste/containers", "GET", None),
    ("/security/events", "GET", None)
]


def simulate_user():
    """Simula un ciudadano o sensor enviando datos"""
    endpoint, method, data = random.choice(ENDPOINTS)
    url = f"{GATEWAY_URL}{endpoint}"

    try:
        if method == "GET":
            resp = requests.get(url, timeout=2)
        else:
            resp = requests.post(url, json=data, timeout=2)

        # Imprimimos solo si hay error, para no ensuciar
        if resp.status_code >= 400:
            print(f"⚠️ Error {resp.status_code} en {endpoint}")
        else:
            print(f"✅ {endpoint} - OK")

    except Exception as e:
        print(f"❌ Fallo de conexión: {e}")


print("🚀 Iniciando simulación de tráfico en Wakanda... (Pulsa Ctrl+C para parar)")
print("Generando carga en http://localhost:8000 ...")

# Usamos 5 hilos a la vez para simular varios usuarios simultáneos
with ThreadPoolExecutor(max_workers=5) as executor:
    while True:
        # Lanzamos 5 peticiones casi a la vez
        for _ in range(5):
            executor.submit(simulate_user)
        # Esperamos un poquito para no saturar tu ordenador
        time.sleep(0.5)