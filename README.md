# Wakanda Smart City - Sistema de Microservicios

Este proyecto implementa una arquitectura de microservicios para la gestión de servicios urbanos (Tráfico, Energía, Agua, Residuos y Seguridad) utilizando **Python (FastAPI)**, **Consul** para descubrimiento de servicios y **Prometheus/Grafana** para observabilidad.

## 🏗 Arquitectura

El sistema consta de:
* **API Gateway (Puerto 8000):** Punto de entrada único. Gestiona el enrutamiento dinámico y la resiliencia (Circuit Breaker propio).
* **Microservicios de Negocio:**
    * `gestion_trafico` (5001): Estado de semáforos.
    * `gestion_energia` (5002): Smart grid y consumo.
    * `gestion_agua` (5003): Presión y fugas.
    * `gestion_residuos` (5004): Contenedores inteligentes.
    * `seguridad_vigilancia` (5005): Alertas en tiempo real.
* **Infraestructura:**
    * **Consul:** Service Registry & Health Checking.
    * **Prometheus:** Recolección de métricas.
    * **Grafana:** Visualización de datos.

## 🚀 Cómo ejecutar el proyecto

### Prerrequisitos
* Docker y Docker Compose instalados.

### Pasos de despliegue
1.  Clonar el repositorio.
2.  Levantar la infraestructura completa:
    ```bash
    docker compose up --build -d
    ```
3.  Verificar que los servicios están activos:
    ```bash
    docker compose ps
    ```

## 🧪 Pruebas y Simulación
Para generar tráfico y ver las métricas en tiempo real, ejecutar el script de simulación:

```bash
python simulation.py
```

## 📊 Monitorización
Una vez el sistema está corriendo, puedes acceder a los paneles de control:

* **Consul (Registro de Servicios):** [http://localhost:8500](http://localhost:8500)
    * *Verifica que todos los servicios tienen el check verde.*
* **Grafana (Dashboards):** [http://localhost:3000](http://localhost:3000)
    * **Usuario:** `admin`
    * **Password:** `wakanda`
    * *Nota: Recuerda añadir Prometheus (`http://prometheus:9090`) como Data Source.*
* **Prometheus (Métricas crudas):** [http://localhost:9090](http://localhost:9090)

## 🔧 Detalles Técnicos
* **Resiliencia:** Implementación de un **Circuit Breaker** manual en el Gateway. Si un servicio falla repetidamente (HTTP 500 o Timeout), el Gateway deja de enviar peticiones temporalmente para permitir su recuperación.
* **Service Discovery:** Los microservicios utilizan un cliente propio (`consul_client.py`) para registrarse automáticamente en Consul al iniciar (`lifespan events`) y desregistrarse al cerrar.
* **Containerización:** Cada servicio cuenta con un `Dockerfile` optimizado basado en `python:3.9-slim`.