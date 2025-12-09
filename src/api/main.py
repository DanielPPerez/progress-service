# src/api/main.py
from fastapi import FastAPI, status
from fastapi.middleware.trustedhost import TrustedHostMiddleware

# Importar el router de métricas
from src.api.routes import metrics_routes

# Importar lo necesario para la inicialización de la base de datos
from src.adapters.repositories.database import init_db
from src.adapters.repositories.base import Base

# Importar los modelos de la base de datos para que se registren en Base.metadata
from src.adapters.repositories import db_models

# --- Inicialización de Base de Datos ---
def setup_db():
    """Inicializa las tablas en la base de datos."""
    try:
        print("Creando tablas en la base de datos si no existen...")
        init_db()
        print("Tablas verificadas/creadas exitosamente.")
    except Exception as e:
        print(f"Error al crear las tablas: {e}")
        print("Asegúrate de que la base de datos esté configurada correctamente.")

# Ejecutar la inicialización
setup_db()

# --- Creación de la Aplicación Principal FastAPI ---
app = FastAPI(
    title="Progress Service - Scriptoria AI",
    description="Microservicio para gestionar el progreso, métricas y logros de los usuarios.",
    version="1.0.0"
)

# Middleware de seguridad (MSTG-NETWORK-1)
# Solo acepta requests del API Gateway o hosts confiables
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["api.scriptoria.com", "localhost", "progress-service", "127.0.0.1"]
)

# --- Inclusión de Rutas ---
app.include_router(metrics_routes.router)

# --- Endpoints de Nivel de Aplicación ---
@app.get("/health", status_code=status.HTTP_200_OK, tags=["Monitoring"])
def health_check():
    """
    Verifica que el servicio esté funcionando correctamente.
    Es útil para sistemas de monitoreo, balanceadores de carga o Kubernetes.
    """
    return {"status": "ok", "service": "ProgressService"}

@app.get("/", status_code=status.HTTP_200_OK, tags=["Info"])
def root():
    """Endpoint raíz con información del servicio."""
    return {
        "service": "Progress Service",
        "version": "1.0.0",
        "description": "Microservicio para gestionar el progreso, métricas y logros de los usuarios"
    }

