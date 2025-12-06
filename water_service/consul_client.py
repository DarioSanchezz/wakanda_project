import requests
import os
import socket

# Configuración por defecto (asume que Consul corre en local o Docker)
CONSUL_HOST = os.getenv("CONSUL_HOST", "localhost")
CONSUL_PORT = int(os.getenv("CONSUL_PORT", 8500))


def register_to_consul(service_name, service_port, service_id=None):
    """
    Registra el servicio en Consul.
    """
    if not service_id:
        service_id = f"{service_name}-{service_port}"

    # Intentamos obtener la IP local de mi máquina
    # Nota: En un despliegue real Docker, esto cambia, pero para desarrollo local funciona.
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # No necesita ser alcanzable realmente, solo para detectar la IP de salida
        s.connect(('8.8.8.8', 80))
        service_ip = s.getsockname()[0]
    except Exception:
        service_ip = '127.0.0.1'
    finally:
        s.close()

    url = f"http://{CONSUL_HOST}:{CONSUL_PORT}/v1/agent/service/register"

    payload = {
        "ID": service_id,
        "Name": service_name,
        "Tags": ["wakanda", "api"],
        "Address": service_ip,
        "Port": service_port,
        # Check de salud: Consul preguntará a esta URL cada 10s si estamos vivos
        "Check": {
            "HTTP": f"http://{service_ip}:{service_port}/health",
            "Interval": "10s",
            "Timeout": "5s",
            "DeregisterCriticalServiceAfter": "1m"
        }
    }

    try:
        response = requests.put(url, json=payload)
        if response.status_code == 200:
            print(f"✅ [Consul] Servicio '{service_name}' registrado exitosamente ID: {service_id}")
        else:
            print(f"❌ [Consul] Error registrando servicio: {response.text}")
    except Exception as e:
        print(f"❌ [Consul] No se pudo conectar a Consul: {e}")


def deregister_from_consul(service_id):
    """
    Desregistra el servicio al cerrarse.
    """
    url = f"http://{CONSUL_HOST}:{CONSUL_PORT}/v1/agent/service/deregister/{service_id}"
    try:
        requests.put(url)
        print(f"👋 [Consul] Servicio '{service_id}' desregistrado.")
    except Exception as e:
        print(f"⚠️ [Consul] Error al desregistrar: {e}")